"""
Test suite for Ganttman FastAPI application
"""

import pytest
from fastapi.testclient import TestClient
from datetime import datetime, timedelta
from main import app, projects, tasks

client = TestClient(app)

# Test data
TEST_PROJECT_ID = "test-project-123"
TEST_TASK_ID = "test-task-123"

@pytest.fixture(autouse=True)
def clear_data():
    """Clear test data before each test"""
    # Clear all projects and tasks
    projects.clear()
    tasks.clear()
    yield
    # Clean up after test
    projects.clear()
    tasks.clear()

def test_read_root():
    """Test the root endpoint returns HTML"""
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Ganttman" in response.text

def test_health_check():
    """Test the health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["version"] == "0.1.0"
    assert "timestamp" in data

def test_get_empty_projects():
    """Test getting projects when none exist"""
    response = client.get("/api/projects")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 0

def test_create_project():
    """Test creating a new project"""
    project_data = {
        "id": TEST_PROJECT_ID,
        "name": "Test Project",
        "description": "A test project",
        "start_date": "2024-06-01T00:00:00",
        "end_date": "2024-12-31T00:00:00"
    }

    response = client.post("/api/projects", json=project_data)
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == TEST_PROJECT_ID
    assert data["name"] == "Test Project"
    assert data["description"] == "A test project"
    assert data["start_date"] == "2024-06-01T00:00:00"
    assert data["end_date"] == "2024-12-31T00:00:00"
    assert "created_at" in data

    # Verify project is stored
    assert TEST_PROJECT_ID in projects

def test_create_project_invalid_dates():
    """Test creating project with invalid dates"""
    project_data = {
        "id": "test-project-invalid",
        "name": "Invalid Project",
        "start_date": "2024-12-31T00:00:00",
        "end_date": "2024-01-01T00:00:00"  # End date before start date
    }

    response = client.post("/api/projects", json=project_data)
    assert response.status_code == 400
    data = response.json()
    assert "detail" in data
    assert "Start date must be before end date" in data["detail"]

def test_get_project():
    """Test getting a specific project"""
    # First create a project
    project_data = {
        "id": TEST_PROJECT_ID,
        "name": "Test Project",
        "start_date": "2024-06-01T00:00:00",
        "end_date": "2024-12-31T00:00:00"
    }
    client.post("/api/projects", json=project_data)

    # Get the project
    response = client.get(f"/api/projects/{TEST_PROJECT_ID}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == TEST_PROJECT_ID
    assert data["name"] == "Test Project"

def test_get_nonexistent_project():
    """Test getting a project that doesn't exist"""
    response = client.get("/api/projects/nonexistent")
    assert response.status_code == 404
    data = response.json()
    assert data["detail"] == "Project not found"

def test_update_project():
    """Test updating an existing project"""
    # Create a project first
    project_data = {
        "id": TEST_PROJECT_ID,
        "name": "Original Name",
        "description": "Original description",
        "start_date": "2024-06-01T00:00:00",
        "end_date": "2024-12-31T00:00:00"
    }
    client.post("/api/projects", json=project_data)

    # Update the project
    update_data = {
        "id": TEST_PROJECT_ID,
        "name": "Updated Name",
        "description": "Updated description",
        "start_date": "2024-06-01T00:00:00",
        "end_date": "2024-12-31T00:00:00"
    }

    response = client.put(f"/api/projects/{TEST_PROJECT_ID}", json=update_data)
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated Name"
    assert data["description"] == "Updated description"

def test_delete_project():
    """Test deleting a project"""
    # Create a project first
    project_data = {
        "id": TEST_PROJECT_ID,
        "name": "Test Project",
        "start_date": "2024-06-01T00:00:00",
        "end_date": "2024-12-31T00:00:00"
    }
    client.post("/api/projects", json=project_data)

    # Add a task to the project
    task_data = {
        "id": TEST_TASK_ID,
        "project_id": TEST_PROJECT_ID,
        "name": "Test Task",
        "start_date": "2024-06-01T00:00:00",
        "end_date": "2024-06-15T00:00:00"
    }
    client.post(f"/api/projects/{TEST_PROJECT_ID}/tasks", json=task_data)

    # Delete the project
    response = client.delete(f"/api/projects/{TEST_PROJECT_ID}")
    assert response.status_code == 204

    # Verify project and its tasks are deleted
    assert TEST_PROJECT_ID not in projects
    assert TEST_TASK_ID not in tasks

def test_get_project_tasks_empty():
    """Test getting tasks for a project when none exist"""
    # Create a project
    project_data = {
        "id": TEST_PROJECT_ID,
        "name": "Test Project",
        "start_date": "2024-06-01T00:00:00",
        "end_date": "2024-12-31T00:00:00"
    }
    client.post("/api/projects", json=project_data)

    # Get tasks
    response = client.get(f"/api/projects/{TEST_PROJECT_ID}/tasks")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 0

def test_create_task():
    """Test creating a new task"""
    # Create a project first
    project_data = {
        "id": TEST_PROJECT_ID,
        "name": "Test Project",
        "start_date": "2024-06-01T00:00:00",
        "end_date": "2024-12-31T00:00:00"
    }
    client.post("/api/projects", json=project_data)

    # Create a task
    task_data = {
        "id": TEST_TASK_ID,
        "project_id": TEST_PROJECT_ID,
        "name": "Test Task",
        "description": "A test task",
        "start_date": "2024-06-01T00:00:00",
        "end_date": "2024-06-15T00:00:00",
        "duration": 15,
        "progress": 0.5,
        "dependencies": [],
        "assignee": "Test User"
    }

    response = client.post(f"/api/projects/{TEST_PROJECT_ID}/tasks", json=task_data)
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == TEST_TASK_ID
    assert data["project_id"] == TEST_PROJECT_ID
    assert data["name"] == "Test Task"
    assert data["description"] == "A test task"
    assert data["assignee"] == "Test User"
    assert data["progress"] == 0.5

    # Verify task is stored
    assert TEST_TASK_ID in tasks

def test_create_task_invalid_dates():
    """Test creating task with invalid dates"""
    # Create a project first
    project_data = {
        "id": TEST_PROJECT_ID,
        "name": "Test Project",
        "start_date": "2024-06-01T00:00:00",
        "end_date": "2024-12-31T00:00:00"
    }
    client.post("/api/projects", json=project_data)

    # Create task with invalid dates
    task_data = {
        "id": TEST_TASK_ID,
        "project_id": TEST_PROJECT_ID,
        "name": "Invalid Task",
        "start_date": "2024-06-15T00:00:00",
        "end_date": "2024-06-01T00:00:00"  # End date before start date
    }

    response = client.post(f"/api/projects/{TEST_PROJECT_ID}/tasks", json=task_data)
    assert response.status_code == 400
    data = response.json()
    assert "detail" in data
    assert "Start date must be before end date" in data["detail"]

def test_create_task_outside_project_dates():
    """Test creating task outside project date range"""
    # Create a project
    project_data = {
        "id": TEST_PROJECT_ID,
        "name": "Test Project",
        "start_date": "2024-06-01T00:00:00",
        "end_date": "2024-12-31T00:00:00"
    }
    client.post("/api/projects", json=project_data)

    # Create task outside project dates
    task_data = {
        "id": TEST_TASK_ID,
        "project_id": TEST_PROJECT_ID,
        "name": "Invalid Task",
        "start_date": "2024-01-01T00:00:00",
        "end_date": "2024-02-01T00:00:00"  # Outside project range
    }

    response = client.post(f"/api/projects/{TEST_PROJECT_ID}/tasks", json=task_data)
    assert response.status_code == 400
    data = response.json()
    assert "detail" in data
    assert "Task dates must be within project dates" in data["detail"]

def test_create_task_invalid_dependency():
    """Test creating task with invalid dependency"""
    # Create a project
    project_data = {
        "id": TEST_PROJECT_ID,
        "name": "Test Project",
        "start_date": "2024-06-01T00:00:00",
        "end_date": "2024-12-31T00:00:00"
    }
    client.post("/api/projects", json=project_data)

    # Create task with invalid dependency
    task_data = {
        "id": TEST_TASK_ID,
        "project_id": TEST_PROJECT_ID,
        "name": "Task with Invalid Dependency",
        "start_date": "2024-06-01T00:00:00",
        "end_date": "2024-06-15T00:00:00",
        "dependencies": ["nonexistent-task"]
    }

    response = client.post(f"/api/projects/{TEST_PROJECT_ID}/tasks", json=task_data)
    assert response.status_code == 400
    data = response.json()
    assert "detail" in data
    assert "Dependency task nonexistent-task not found" in data["detail"]

def test_get_task():
    """Test getting a specific task"""
    # Create project and task
    project_data = {
        "id": TEST_PROJECT_ID,
        "name": "Test Project",
        "start_date": "2024-06-01T00:00:00",
        "end_date": "2024-12-31T00:00:00"
    }
    client.post("/api/projects", json=project_data)

    task_data = {
        "id": TEST_TASK_ID,
        "project_id": TEST_PROJECT_ID,
        "name": "Test Task",
        "start_date": "2024-06-01T00:00:00",
        "end_date": "2024-06-15T00:00:00"
    }
    client.post(f"/api/projects/{TEST_PROJECT_ID}/tasks", json=task_data)

    # Get the task
    response = client.get(f"/api/projects/{TEST_PROJECT_ID}/tasks/{TEST_TASK_ID}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == TEST_TASK_ID
    assert data["project_id"] == TEST_PROJECT_ID
    assert data["name"] == "Test Task"

def test_get_nonexistent_task():
    """Test getting a task that doesn't exist"""
    # Create a project first
    project_data = {
        "id": TEST_PROJECT_ID,
        "name": "Test Project",
        "start_date": "2024-06-01T00:00:00",
        "end_date": "2024-12-31T00:00:00"
    }
    client.post("/api/projects", json=project_data)

    response = client.get(f"/api/projects/{TEST_PROJECT_ID}/tasks/nonexistent")
    assert response.status_code == 404
    data = response.json()
    assert data["detail"] == "Task not found"

def test_update_task():
    """Test updating an existing task"""
    # Create project and task
    project_data = {
        "id": TEST_PROJECT_ID,
        "name": "Test Project",
        "start_date": "2024-06-01T00:00:00",
        "end_date": "2024-12-31T00:00:00"
    }
    client.post("/api/projects", json=project_data)

    task_data = {
        "id": TEST_TASK_ID,
        "project_id": TEST_PROJECT_ID,
        "name": "Original Name",
        "start_date": "2024-06-01T00:00:00",
        "end_date": "2024-06-15T00:00:00"
    }
    client.post(f"/api/projects/{TEST_PROJECT_ID}/tasks", json=task_data)

    # Update the task
    update_data = {
        "id": TEST_TASK_ID,
        "project_id": TEST_PROJECT_ID,
        "name": "Updated Name",
        "description": "Updated description",
        "start_date": "2024-06-01T00:00:00",
        "end_date": "2024-06-20T00:00:00",
        "duration": 19,
        "progress": 0.75,
        "dependencies": [],
        "assignee": "Updated User"
    }

    response = client.put(f"/api/projects/{TEST_PROJECT_ID}/tasks/{TEST_TASK_ID}", json=update_data)
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated Name"
    assert data["description"] == "Updated description"
    assert data["assignee"] == "Updated User"
    assert data["progress"] == 0.75

def test_delete_task():
    """Test deleting a task"""
    # Create project and task
    project_data = {
        "id": TEST_PROJECT_ID,
        "name": "Test Project",
        "start_date": "2024-06-01T00:00:00",
        "end_date": "2024-12-31T00:00:00"
    }
    client.post("/api/projects", json=project_data)

    task_data = {
        "id": TEST_TASK_ID,
        "project_id": TEST_PROJECT_ID,
        "name": "Test Task",
        "start_date": "2024-06-01T00:00:00",
        "end_date": "2024-06-15T00:00:00"
    }
    client.post(f"/api/projects/{TEST_PROJECT_ID}/tasks", json=task_data)

    # Delete the task
    response = client.delete(f"/api/projects/{TEST_PROJECT_ID}/tasks/{TEST_TASK_ID}")
    assert response.status_code == 204

    # Verify task is deleted
    assert TEST_TASK_ID not in tasks

def test_get_gantt_data():
    """Test getting Gantt chart data"""
    # Create project and tasks
    project_data = {
        "id": TEST_PROJECT_ID,
        "name": "Test Project",
        "start_date": "2024-06-01T00:00:00",
        "end_date": "2024-12-31T00:00:00"
    }
    client.post("/api/projects", json=project_data)

    task1_data = {
        "id": "task-1",
        "project_id": TEST_PROJECT_ID,
        "name": "Task 1",
        "start_date": "2024-06-01T00:00:00",
        "end_date": "2024-06-15T00:00:00"
    }
    client.post(f"/api/projects/{TEST_PROJECT_ID}/tasks", json=task1_data)

    task2_data = {
        "id": "task-2",
        "project_id": TEST_PROJECT_ID,
        "name": "Task 2",
        "start_date": "2024-06-16T00:00:00",
        "end_date": "2024-07-01T00:00:00"
    }
    client.post(f"/api/projects/{TEST_PROJECT_ID}/tasks", json=task2_data)

    # Get Gantt data
    response = client.get(f"/api/projects/{TEST_PROJECT_ID}/gantt")
    assert response.status_code == 200
    data = response.json()
    assert data["project"]["id"] == TEST_PROJECT_ID
    assert data["project"]["name"] == "Test Project"
    assert len(data["tasks"]) == 2
    assert data["tasks"][0]["name"] == "Task 1"
    assert data["tasks"][1]["name"] == "Task 2"

def test_render_gantt_chart():
    """Test rendering Gantt chart"""
    # Create project and tasks
    project_data = {
        "id": TEST_PROJECT_ID,
        "name": "Test Project",
        "start_date": "2024-06-01T00:00:00",
        "end_date": "2024-12-31T00:00:00"
    }
    client.post("/api/projects", json=project_data)

    task1_data = {
        "id": "task-1",
        "project_id": TEST_PROJECT_ID,
        "name": "Task 1",
        "start_date": "2024-06-01T00:00:00",
        "end_date": "2024-06-15T00:00:00",
        "assignee": "John Doe",
        "progress": 0.5
    }
    client.post(f"/api/projects/{TEST_PROJECT_ID}/tasks", json=task1_data)

    # Render Gantt chart
    response = client.post(f"/api/projects/{TEST_PROJECT_ID}/gantt/render")
    assert response.status_code == 200
    data = response.json()
    assert data["project_name"] == "Test Project"
    assert "gantt" in data["chart"]
    assert "title Test Project" in data["chart"]
    assert "Task 1 (John Doe) : 2024-06-01, 2024-06-15 :::50%" in data["chart"]

def test_error_handlers():
    """Test custom error handlers"""
    # Test 404 handler
    response = client.get("/nonexistent")
    assert response.status_code == 404
    data = response.json()
    assert "error" in data
    assert "Resource not found" in data["error"]

    # Test 500 handler with invalid JSON
    response = client.post("/api/projects", data="invalid json")
    assert response.status_code == 500
    data = response.json()
    assert "error" in data
    assert "Internal server error" in data["error"]

def test_project_with_multiple_tasks():
    """Test project with multiple tasks and dependencies"""
    # Create project
    project_data = {
        "id": TEST_PROJECT_ID,
        "name": "Complex Project",
        "start_date": "2024-01-01T00:00:00",
        "end_date": "2024-03-31T00:00:00"
    }
    client.post("/api/projects", json=project_data)

    # Create tasks with dependencies
    task1_data = {
        "id": "task-1",
        "project_id": TEST_PROJECT_ID,
        "name": "Planning",
        "start_date": "2024-01-01T00:00:00",
        "end_date": "2024-01-15T00:00:00"
    }
    client.post(f"/api/projects/{TEST_PROJECT_ID}/tasks", json=task1_data)

    task2_data = {
        "id": "task-2",
        "project_id": TEST_PROJECT_ID,
        "name": "Design",
        "start_date": "2024-01-10T00:00:00",
        "end_date": "2024-02-15T00:00:00",
        "dependencies": ["task-1"]
    }
    client.post(f"/api/projects/{TEST_PROJECT_ID}/tasks", json=task2_data)

    task3_data = {
        "id": "task-3",
        "project_id": TEST_PROJECT_ID,
        "name": "Development",
        "start_date": "2024-02-01T00:00:00",
        "end_date": "2024-03-20T00:00:00",
        "dependencies": ["task-2"]
    }
    client.post(f"/api/projects/{TEST_PROJECT_ID}/tasks", json=task3_data)

    # Verify all tasks are created
    response = client.get(f"/api/projects/{TEST_PROJECT_ID}/tasks")
    assert response.status_code == 200
    tasks_data = response.json()
    assert len(tasks_data) == 3

    # Verify dependencies are preserved
    assert tasks_data[1]["dependencies"] == ["task-1"]
    assert tasks_data[2]["dependencies"] == ["task-2"]