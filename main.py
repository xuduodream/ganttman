"""
Ganttman - FastAPI web application for creating Gantt charts

A comprehensive project management tool with Gantt chart visualization
built with FastAPI, featuring both REST API and web interface.
"""

import uuid
import datetime
from typing import List, Optional, Dict, Any
from fastapi import FastAPI, HTTPException, Request, Form
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from dataclasses import dataclass

app = FastAPI(
    title="Ganttman",
    description="FastAPI web application for creating Gantt charts",
    version="0.1.0"
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Setup templates
templates = Jinja2Templates(directory="templates")

# In-memory storage (replace with database in production)
projects: Dict[str, "ProjectItem"] = {}
tasks: Dict[str, "TaskItem"] = {}

# Pydantic models for request/response validation
class TaskItem(BaseModel):
    id: str
    project_id: str
    name: str
    description: Optional[str] = None
    start_date: datetime.datetime
    end_date: datetime.datetime
    duration: int  # in days
    progress: float = 0.0
    dependencies: List[str] = []  # List of task IDs this task depends on
    assignee: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "id": "task-123",
                "project_id": "project-123",
                "name": "Design UI",
                "description": "Create user interface designs",
                "start_date": "2024-01-01T00:00:00",
                "end_date": "2024-01-15T00:00:00",
                "duration": 15,
                "progress": 0.0,
                "dependencies": [],
                "assignee": "John Doe"
            }
        }

class ProjectItem(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    start_date: datetime.datetime
    end_date: datetime.datetime
    tasks: List[TaskItem] = []
    created_at: datetime.datetime

    class Config:
        json_schema_extra = {
            "example": {
                "id": "project-123",
                "name": "Website Redesign",
                "description": "Complete redesign of company website",
                "start_date": "2024-01-01T00:00:00",
                "end_date": "2024-03-31T00:00:00",
                "tasks": [],
                "created_at": "2024-01-01T00:00:00"
            }
        }

# API Endpoints

@app.get("/api/projects", response_model=List[ProjectItem])
async def get_projects():
    """Get all projects"""
    return list(projects.values())

@app.post("/api/projects", response_model=ProjectItem, status_code=201)
async def create_project(project: ProjectItem):
    """Create a new project"""
    # Validate dates
    if project.start_date >= project.end_date:
        raise HTTPException(status_code=400, detail="Start date must be before end date")

    projects[project.id] = project
    return project

@app.get("/api/projects/{project_id}", response_model=ProjectItem)
async def get_project(project_id: str):
    """Get a specific project by ID"""
    if project_id not in projects:
        raise HTTPException(status_code=404, detail="Project not found")
    return projects[project_id]

@app.put("/api/projects/{project_id}", response_model=ProjectItem)
async def update_project(project_id: str, project: ProjectItem):
    """Update an existing project"""
    if project_id not in projects:
        raise HTTPException(status_code=404, detail="Project not found")

    # Validate dates
    if project.start_date >= project.end_date:
        raise HTTPException(status_code=400, detail="Start date must be before end date")

    projects[project_id] = project
    return project

@app.delete("/api/projects/{project_id}", status_code=204)
async def delete_project(project_id: str):
    """Delete a project and all its tasks"""
    if project_id not in projects:
        raise HTTPException(status_code=404, detail="Project not found")

    # Delete all tasks for this project
    task_ids_to_delete = [task_id for task_id, task in tasks.items() if task.project_id == project_id]
    for task_id in task_ids_to_delete:
        del tasks[task_id]

    # Delete the project
    del projects[project_id]
    return None

@app.get("/api/projects/{project_id}/tasks", response_model=List[TaskItem])
async def get_project_tasks(project_id: str):
    """Get all tasks for a specific project"""
    if project_id not in projects:
        raise HTTPException(status_code=404, detail="Project not found")

    project_tasks = [task for task in tasks.values() if task.project_id == project_id]
    return project_tasks

@app.post("/api/projects/{project_id}/tasks", response_model=TaskItem, status_code=201)
async def create_task(project_id: str, task: TaskItem):
    """Create a new task for a project"""
    if project_id not in projects:
        raise HTTPException(status_code=404, detail="Project not found")

    # Validate task dates
    if task.start_date >= task.end_date:
        raise HTTPException(status_code=400, detail="Start date must be before end date")

    # Validate task is within project dates
    project = projects[project_id]
    if task.start_date < project.start_date or task.end_date > project.end_date:
        raise HTTPException(status_code=400, detail="Task dates must be within project dates")

    # Validate dependencies exist
    for dep_id in task.dependencies:
        if dep_id not in tasks or tasks[dep_id].project_id != project_id:
            raise HTTPException(status_code=400, detail=f"Dependency task {dep_id} not found")

    tasks[task.id] = task
    return task

@app.get("/api/projects/{project_id}/tasks/{task_id}", response_model=TaskItem)
async def get_task(project_id: str, task_id: str):
    """Get a specific task by ID"""
    if project_id not in projects:
        raise HTTPException(status_code=404, detail="Project not found")

    if task_id not in tasks or tasks[task_id].project_id != project_id:
        raise HTTPException(status_code=404, detail="Task not found")

    return tasks[task_id]

@app.put("/api/projects/{project_id}/tasks/{task_id}", response_model=TaskItem)
async def update_task(project_id: str, task_id: str, task: TaskItem):
    """Update an existing task"""
    if project_id not in projects:
        raise HTTPException(status_code=404, detail="Project not found")

    if task_id not in tasks or tasks[task_id].project_id != project_id:
        raise HTTPException(status_code=404, detail="Task not found")

    # Validate task dates
    if task.start_date >= task.end_date:
        raise HTTPException(status_code=400, detail="Start date must be before end date")

    # Validate task is within project dates
    project = projects[project_id]
    if task.start_date < project.start_date or task.end_date > project.end_date:
        raise HTTPException(status_code=400, detail="Task dates must be within project dates")

    # Validate dependencies exist
    for dep_id in task.dependencies:
        if dep_id not in tasks or tasks[dep_id].project_id != project_id:
            raise HTTPException(status_code=400, detail=f"Dependency task {dep_id} not found")

    tasks[task_id] = task
    return task

@app.delete("/api/projects/{project_id}/tasks/{task_id}", status_code=204)
async def delete_task(project_id: str, task_id: str):
    """Delete a task"""
    if project_id not in projects:
        raise HTTPException(status_code=404, detail="Project not found")

    if task_id not in tasks or tasks[task_id].project_id != project_id:
        raise HTTPException(status_code=404, detail="Task not found")

    del tasks[task_id]
    return None

@app.get("/api/projects/{project_id}/gantt")
async def get_gantt_data(project_id: str):
    """Get Gantt chart data for a project"""
    if project_id not in projects:
        raise HTTPException(status_code=404, detail="Project not found")

    project = projects[project_id]
    project_tasks = [task for task in tasks.values() if task.project_id == project_id]

    # Convert to Gantt chart format
    gantt_data = {
        "project": {
            "id": project.id,
            "name": project.name,
            "start_date": project.start_date.isoformat(),
            "end_date": project.end_date.isoformat()
        },
        "tasks": []
    }

    for task in project_tasks:
        gantt_data["tasks"].append({
            "id": task.id,
            "name": task.name,
            "start_date": task.start_date.isoformat(),
            "end_date": task.end_date.isoformat(),
            "duration": task.duration,
            "progress": task.progress,
            "dependencies": task.dependencies,
            "assignee": task.assignee
        })

    return gantt_data

@app.post("/api/projects/{project_id}/gantt/render")
async def render_gantt_chart(project_id: str):
    """Generate Gantt chart visualization data"""
    if project_id not in projects:
        raise HTTPException(status_code=404, detail="Project not found")

    project = projects[project_id]
    project_tasks = [task for task in tasks.values() if task.project_id == project_id]

    # Generate Mermaid.js Gantt chart syntax
    mermaid_chart = generate_mermaid_gantt(project, project_tasks)

    return {
        "project_name": project.name,
        "chart": mermaid_chart
    }

def generate_mermaid_gantt(project: ProjectItem, tasks: List[TaskItem]) -> str:
    """Generate Mermaid.js Gantt chart syntax"""
    chart_lines = [
        "gantt",
        "    title " + project.name,
        f"    dateFormat  YYYY-MM-DD",
        f"    section {project.name}"
    ]

    for task in tasks:
        # Format date range
        start_date = task.start_date.strftime("%Y-%m-%d")
        end_date = task.end_date.strftime("%Y-%m-%d")

        # Create task line with progress
        progress_marker = f" :::{int(task.progress * 100)}%" if task.progress > 0 else ""
        assignee_info = f" ({task.assignee})" if task.assignee else ""

        chart_lines.append(f"    {task.name} {assignee_info} : {start_date}, {end_date}{progress_marker}")

    return "\n".join(chart_lines)

# Web Interface Routes

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """Main page with Gantt chart interface"""
    return templates.TemplateResponse("index.html", {
        "request": request,
        "projects": projects,
        "tasks": tasks
    })

@app.get("/project/{project_id}", response_class=HTMLResponse)
async def project_page(request: Request, project_id: str):
    """Project-specific page with Gantt chart"""
    if project_id not in projects:
        raise HTTPException(status_code=404, detail="Project not found")

    project = projects[project_id]
    project_tasks = [task for task in tasks.values() if task.project_id == project_id]

    return templates.TemplateResponse("index.html", {
        "request": request,
        "projects": projects,
        "tasks": tasks,
        "current_project": project,
        "current_project_tasks": project_tasks
    })

# Error handlers
@app.exception_handler(404)
async def not_found_handler(request: Request, exc: HTTPException):
    """Custom 404 error handler"""
    return JSONResponse(
        status_code=404,
        content={"error": "Resource not found", "detail": str(exc.detail)}
    )

@app.exception_handler(500)
async def server_error_handler(request: Request, exc: Exception):
    """Custom 500 error handler"""
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "detail": str(exc)}
    )

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.datetime.now().isoformat(),
        "version": "0.1.0"
    }

# Initialize with sample data for testing
@app.on_event("startup")
async def startup_event():
    """Initialize application with sample data"""
    # Create sample project if none exist
    if not projects:
        sample_project = ProjectItem(
            id=str(uuid.uuid4()),
            name="Sample Project",
            description="A sample project to demonstrate Gantt charts",
            start_date=datetime.datetime(2024, 1, 1),
            end_date=datetime.datetime(2024, 3, 31),
            tasks=[],
            created_at=datetime.datetime.now()
        )
        projects[sample_project.id] = sample_project

        # Add sample tasks
        sample_task1 = TaskItem(
            id=str(uuid.uuid4()),
            project_id=sample_project.id,
            name="Project Planning",
            description="Define project scope and requirements",
            start_date=datetime.datetime(2024, 1, 1),
            end_date=datetime.datetime(2024, 1, 15),
            duration=15,
            progress=0.8,
            dependencies=[],
            assignee="Alice Johnson"
        )
        tasks[sample_task1.id] = sample_task1

        sample_task2 = TaskItem(
            id=str(uuid.uuid4()),
            project_id=sample_project.id,
            name="Design Phase",
            description="Create UI/UX designs",
            start_date=datetime.datetime(2024, 1, 10),
            end_date=datetime.datetime(2024, 2, 15),
            duration=36,
            progress=0.3,
            dependencies=[sample_task1.id],
            assignee="Bob Smith"
        )
        tasks[sample_task2.id] = sample_task2

        sample_task3 = TaskItem(
            id=str(uuid.uuid4()),
            project_id=sample_project.id,
            name="Development",
            description="Implement features",
            start_date=datetime.datetime(2024, 2, 1),
            end_date=datetime.datetime(2024, 3, 20),
            duration=50,
            progress=0.0,
            dependencies=[sample_task2.id],
            assignee="Charlie Brown"
        )
        tasks[sample_task3.id] = sample_task3