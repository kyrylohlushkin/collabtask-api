import uuid


def test_create_project_and_task(client):
    unique_id = uuid.uuid4().hex[:8]

    username = f"flowuser_{unique_id}"
    email = f"flowuser_{unique_id}@example.com"
    project_name = f"Test Project {unique_id}"

    # 1. register user
    register_response = client.post(
        "/auth/register",
        json={
            "username": username,
            "email": email,
            "password": "testpassword"
        }
    )

    assert register_response.status_code == 201

    # 2. login
    login_response = client.post(
        "/auth/login",
        json={
            "username": username,
            "password": "testpassword"
        }
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    headers = {
        "Authorization": f"Bearer {token}"
    }

    # 3. create project
    project_response = client.post(
        "/projects/",
        json={
            "name": project_name,
            "description": "Project created by test"
        },
        headers=headers
    )

    assert project_response.status_code == 201

    project_id = project_response.json()["id"]

    # 4. create task
    task_response = client.post(
        f"/projects/{project_id}/tasks",
        json={
            "title": "Test Task",
            "description": "Task created by test",
            "status": "todo",
            "priority": "medium",
            "deadline": None,
            "assignee_id": None
        },
        headers=headers
    )

    assert task_response.status_code == 201

    data = task_response.json()
    assert data["title"] == "Test Task"
    assert data["status"] == "todo"
    assert data["priority"] == "medium"
