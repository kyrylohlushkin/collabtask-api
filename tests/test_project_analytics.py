import uuid
from datetime import datetime


def test_project_analytics_flow(client):
    # Генерируем уникальные данные
    unique_suffix = f"{int(datetime.now().timestamp())}_{uuid.uuid4().hex[:8]}"

    username = f"analytics_user_{unique_suffix}"
    email = f"analytics_{unique_suffix}@example.com"
    project_name = f"Analytics Project Test {unique_suffix}"

    # =========================================
    # 1. REGISTER USER
    # =========================================
    register_response = client.post(
        "/auth/register",
        json={
            "username": username,
            "email": email,
            "password": "testpassword"
        }
    )

    assert register_response.status_code in [200, 201], f"Register failed: {register_response.status_code}"

    # =========================================
    # 2. LOGIN
    # =========================================
    login_response = client.post(
        "/auth/login",
        json={
            "username": username,
            "password": "testpassword"
        }
    )

    assert login_response.status_code == 200, "Login failed"

    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # =========================================
    # 3. CREATE PROJECT
    # =========================================
    project_response = client.post(
        "/projects/",
        json={
            "name": project_name,  # ← теперь уникальное
            "description": "Project for analytics testing"
        },
        headers=headers
    )

    assert project_response.status_code in [200, 201], f"Project creation failed: {project_response.status_code}"

    project_data = project_response.json()
    project_id = project_data["id"]

    # =========================================
    # 4. CREATE TASK 1
    # =========================================
    task_1_response = client.post(
        f"/projects/{project_id}/tasks",
        json={
            "title": "Backend API",
            "description": "Develop backend",
            "estimated_hours": 12,
            "priority": "high",
            "status": "done"
        },
        headers=headers
    )

    assert task_1_response.status_code in [200, 201]
    task_1 = task_1_response.json()
    task_1_id = task_1["id"]

    # =========================================
    # 5. CREATE TASK 2
    # =========================================
    task_2_response = client.post(
        f"/projects/{project_id}/tasks",
        json={
            "title": "Database Design",
            "description": "Create PostgreSQL schema",
            "estimated_hours": 8,
            "priority": "medium",
            "status": "todo"
        },
        headers=headers
    )

    assert task_2_response.status_code in [200, 201]
    task_2 = task_2_response.json()
    task_2_id = task_2["id"]

    # =========================================
    # 6. UPDATE TASK 1
    # =========================================
    update_task_response = client.put(
        f"/projects/{project_id}/tasks/{task_1_id}",
        json={
            "title": "Backend API",
            "description": "Develop backend",
            "estimated_hours": 12,
            "actual_hours": 15,
            "priority": "high",
            "status": "done"
        },
        headers=headers
    )

    assert update_task_response.status_code in [200, 201]

    # =========================================
    # 7. CREATE TASK DEPENDENCY
    # =========================================
    dependency_response = client.post(
        f"/projects/{project_id}/tasks/{task_1_id}/dependencies/{task_2_id}",
        headers=headers
    )

    assert dependency_response.status_code in [200, 201, 204]

    # =========================================
    # 8. ANALYTICS REQUEST
    # =========================================
    analytics_response = client.get(
        f"/analytics/projects/{project_id}",
        headers=headers
    )

    assert analytics_response.status_code == 200, analytics_response.text

    analytics_data = analytics_response.json()

    # Проверки аналитики
    assert "ml_task_estimations" in analytics_data
    assert isinstance(analytics_data["ml_task_estimations"], list)

    assert "monte_carlo_forecast" in analytics_data
    mc = analytics_data["monte_carlo_forecast"]
    assert "optimistic_hours" in mc
    assert "expected_hours" in mc
    assert "pessimistic_hours" in mc

    assert "pert_analysis" in analytics_data
    pert = analytics_data["pert_analysis"]
    assert "critical_path" in pert
    assert "expected_duration" in pert
    assert "probability_of_on_time_delivery" in pert

    # Логические проверки
    assert mc["optimistic_hours"] <= mc["expected_hours"] <= mc["pessimistic_hours"]
    assert 0 <= pert["probability_of_on_time_delivery"] <= 1
