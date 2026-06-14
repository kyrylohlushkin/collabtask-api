from typing import List, Dict


def prepare_history_data(db_tasks: List) -> List[Dict]:
    history = []
    for task in db_tasks:
        if task.assignee_id is not None and task.actual_hours is not None:
            history.append({
                "assignee_id": task.assignee_id,
                "actual_hours": task.actual_hours,
                "estimated_hours": task.estimated_hours
            })
    return history


def prepare_current_data(db_tasks: List) -> List[Dict]:
    current = []
    for task in db_tasks:
        if task.assignee_id is not None:
            current.append({
                "assignee_id": task.assignee_id,
                "estimated_hours": task.estimated_hours
            })
    return current
