from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.task import Task
from app.models.task_dependency import TaskDependency

from app.ml.predictor import calculate_ai_bounds_for_task
from app.ml.monte_carlo import run_monte_carlo_simulation
from app.ml.regression import train_developer_models
from app.ml.features import (
    prepare_history_data,
    prepare_current_data
)

from app.services.pert_analysis import calculate_pert_cpm


def analyze_project(db: Session, project_id: int):
    project_tasks = db.query(Task).filter(Task.project_id == project_id).all()
    if not project_tasks:
        raise HTTPException(status_code=404, detail="Project tasks not found")

    # Убрали raise HTTPException, если истории нет — регрессия сама подтянет синтетический датасет
    history_tasks = db.query(Task).filter(
        Task.status == "done",
        Task.actual_hours.isnot(None)
    ).all()

    history_data = prepare_history_data(history_tasks)
    current_data = prepare_current_data(project_tasks)

    dev_models, default_model = train_developer_models(history_data)

    pert_tasks = []
    for task in project_tasks:
        # Если estimated_hours равен None или 0, даем дефолт, чтобы не ломать ML
        est_hours = task.estimated_hours if task.estimated_hours else 1.0

        ai_prediction = calculate_ai_bounds_for_task(
            estimated_hours=est_hours,
            assignee_id=task.assignee_id,
            dev_models=dev_models,
            default_model=default_model
        )

        task.time_optimistic = ai_prediction["time_optimistic"]
        task.time_realistic = ai_prediction["time_realistic"]
        task.time_pessimistic = ai_prediction["time_pessimistic"]

        # Исправили ключи на a, m, b в соответствии с методологией PERT
        pert_tasks.append({
            'id': task.id,
            "title": task.title,
            "a": task.time_optimistic,
            "m": task.time_realistic,
            "b": task.time_pessimistic
        })
    db.commit()

    monte_carlo_result = run_monte_carlo_simulation(
        current_tasks=current_data,
        developer_models=dev_models,
        default_model=default_model
    )

    dependencies_db = db.query(TaskDependency).all()

    dependencies = []
    for dep in dependencies_db:
        # Исправлена опечатка parrent_task_id -> parent_task_id
        parent_id = getattr(dep, 'parent_task_id', getattr(dep, 'parrent_task_id', None))
        dependencies.append(
            (
                parent_id,
                dep.child_task_id
            )
        )

    pert_result = calculate_pert_cpm(
        tasks_list=pert_tasks,
        dependencies=dependencies,
        deadline_hours=monte_carlo_result["expected_hours"]
    )

    return {
        "ml_forecast": {
            "tasks_analyzed": len(project_tasks)
        },
        "ml_task_estimations": pert_tasks,

        "monte_carlo_forecast": {
            "optimistic_hours": round(monte_carlo_result["optimistic_hours"], 2),
            "expected_hours": round(monte_carlo_result["expected_hours"], 2),
            "pessimistic_hours": round(monte_carlo_result["pessimistic_hours"], 2)
        },
        "pert_analysis": pert_result
    }
