import numpy as np
from typing import List, Dict


def run_monte_carlo_simulation(
        current_tasks: List[Dict],
        developer_models: Dict,
        default_model: Dict,
        simulations: int = 10000
) -> Dict:
    total_project_durations = []

    for _ in range(simulations):
        simulated_project_time = 0.0

        for task in current_tasks:
            uid = task['assignee_id']
            est = task['estimated_hours']

            if uid in developer_models:
                base_pred = developer_models[uid]['model'].predict([[est]])[0]
                std_dev = developer_models[uid]['std_dev']
            else:
                base_pred = default_model['model'].predict([[est]])[0]
                std_dev = default_model['std_dev']

            base_pred = max(0.1, base_pred)

            random_task_time = np.random.normal(loc=base_pred, scale=std_dev)
            simulated_project_time += max(0.1, random_task_time)

        total_project_durations.append(simulated_project_time)

    total_project_durations = np.array(total_project_durations)

    return{
        "optimistic_hours": np.percentile(total_project_durations, 10),
        "expected_hours": np.percentile(total_project_durations, 50),
        "pessimistic_hours": np.percentile(total_project_durations, 90)
    }
