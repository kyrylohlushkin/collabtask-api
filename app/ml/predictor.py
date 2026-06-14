from typing import List
import numpy as np
from app.ml.features import prepare_current_data, prepare_history_data
from app.ml.regression import train_developer_models
from app.ml.monte_carlo import run_monte_carlo_simulation


def make_project_forecast(db_history_tasks: List, db_current_data_tasks: List) -> dict:
    history_data = prepare_history_data(db_history_tasks)
    current_data = prepare_current_data(db_current_data_tasks)

    if not current_data:
        return {"error": "No tasks to predict"}

    dev_models, default_models = train_developer_models(history_data)

    forecast = run_monte_carlo_simulation(current_data, dev_models, default_models)

    return forecast


def calculate_ai_bounds_for_task(estimated_hours: float, assignee_id:int, dev_models: dict, default_model: dict) -> dict:
    if assignee_id in dev_models:
        model = dev_models[assignee_id]['model']
        std_dev = dev_models[assignee_id]['std_dev']
    else:
        model = default_model["model"]
        std_dev = default_model["std_dev"]

    if model is not None:
        m = float(model.predict([[estimated_hours]])[0])
    else:
        m = estimated_hours

    m = max(0.1, round(m, 1))
    a = max(estimated_hours * 0.1, m - 1.5 * std_dev)
    b = m + 2.0 * std_dev

    return {
        "time_optimistic": float(round(max(0.1, a), 1)),
        "time_realistic": float(round(m, 1)),
        "time_pessimistic": float(round(b, 1))
    }
