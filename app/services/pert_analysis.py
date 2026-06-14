import math
from typing import List, Dict, Tuple, Set
from scipy.stats import norm


def calculate_pert_cpm(tasks_list: List[Dict], dependencies: List[Tuple[int, int]], deadline_hours: float) -> Dict:
    if not tasks_list:
        return {"error": "Tasks list is empty"}

    # Tasks indexing
    tasks_dict = {t['id']: t for t in tasks_list}
    task_ids = list(tasks_dict.keys())

    # Calculating PERT for every i task
    for t in tasks_list:
        a, m, b = t['a'], t['m'], t['b']

        t['expected_duration'] = (a + 4 * m + b) / 6.0
        t['variance'] = ((b - a) / 6.0) ** 2

    adj_list: Dict[int, List[int]] = {tid: [] for tid in task_ids}
    in_degree: Dict[int, int] = {tid: 0 for tid in task_ids}
    preds: Dict[int, List[int]] = {tid: [] for tid in task_ids}

    # Making list of adjacencies
    for parent, child in dependencies:
        if parent in adj_list and child in adj_list:
            adj_list[parent].append(child)
            in_degree[child] += 1
            preds[child].append(parent)

    # Topological sorting
    queue = [tid for tid in task_ids if in_degree[tid] == 0]
    topological_order = []

    while queue:
        u = queue.pop(0)
        topological_order.append(u)
        for v in adj_list[u]:
            in_degree[v] -= 1
            if in_degree[v] == 0:
                queue.append(v)

    if len(topological_order) != len(task_ids):
        return {"error": "There is a cycle in tasks column. Column must be acyclic"}

    # Critical path method(early terms)
    early_start = {tid: 0.0 for tid in task_ids}
    early_finish = {tid: 0.0 for tid in task_ids}

    for uid in topological_order:
        t = tasks_dict[uid]
        dur = t['expected_duration']

        if preds[uid]:
            early_start[uid] = max(early_finish[p] for p in preds[uid])
        else:
            early_start[uid] = 0.0

        early_finish[uid] = early_start[uid] + dur

    project_expected_duration = max(early_finish.values()) if early_finish else 0.0

    # Critical path method(late terms)
    late_start = {tid: 0.0 for tid in task_ids}
    late_finish = {tid: project_expected_duration for tid in task_ids}

    for uid in reversed(topological_order):
        t = tasks_dict[uid]
        dur = t['expected_duration']
        if adj_list[uid]:
            late_finish[uid] = min(late_start[c] for c in adj_list[uid])
        late_start[uid] = late_finish[uid] - dur

    critical_path_ids = []
    total_variance_crit = 0.0

    for uid in topological_order:
        reserve = late_start[uid] - early_start[uid]
        if abs(reserve) < 1e-5:
            critical_path_ids.append(uid)
            total_variance_crit += tasks_dict[uid]['variance']

    critical_path_titles = [tasks_dict[tid]['title'] for tid in critical_path_ids]

    # Central Limit Theorem
    std_dev_crit = math.sqrt(total_variance_crit) if total_variance_crit > 0 else 1.0

    z_score = (deadline_hours - project_expected_duration) / std_dev_crit

    probability = float(norm.cdf(z_score))

    return {
        "critical_path": critical_path_titles,
        "expected_duration": round(project_expected_duration, 2),
        "variance": round(total_variance_crit, 4),
        "probability_of_on_time_delivery": round(probability, 4)
    }
