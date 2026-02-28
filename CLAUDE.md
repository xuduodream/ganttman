# Ganttman Development Guide

## Project Overview
Ganttman is a FastAPI web application for creating and managing Gantt charts. It provides both a REST API and a web interface for project and task management.

## Architecture
- **Backend**: FastAPI with in-memory storage (can be extended to database)
- **Frontend**: HTML/CSS/JavaScript with Jinja2 templates
- **Gantt Visualization**: Mermaid.js for chart rendering
- **Data Models**: Pydantic models for validation

## Quick Start
```bash
# Install dependencies
pip install -r requirements.txt

# Run the application
uvicorn main:app --reload

# API documentation available at:
# - http://localhost:8000/docs (Swagger UI)
# - http://localhost:8000/redoc (ReDoc)
```

## Project Structure
```
ganttman/
├── main.py                 # FastAPI application entry point
├── pyproject.toml         # Project configuration
├── requirements.txt       # Python dependencies
├── CLAUDE.md             # This file
├── templates/
│   └── index.html         # Main web interface
├── static/
│   ├── css/
│   │   └── style.css      # Modern styling with gradients
│   └── js/
│       └── main.js        # Gantt chart JavaScript
└── README.md              # Project documentation
```

## Development Commands

### Running the Application
```bash
# Development mode with auto-reload
uvicorn main:app --reload --host=0.0.0.0 --port=8000

# Production mode
uvicorn main:app --host=0.0.0.0 --port=8000
```

### Testing
```bash
# Run tests (if created)
python -m pytest

# Test API endpoints
curl -X GET "http://localhost:8000/api/projects"
curl -X POST "http://localhost:8000/api/projects" -H "Content-Type: application/json" -d '{"name": "Test Project", "description": "A test project", "start_date": "2024-01-01T00:00:00", "end_date": "2024-12-31T00:00:00"}'
```

### Code Quality
```bash
# Format code (if configured)
black .

# Lint code (if configured)
flake8 .
```

## API Endpoints

### Projects
- `GET /api/projects` - Get all projects
- `POST /api/projects` - Create new project
- `GET /api/projects/{project_id}` - Get specific project
- `PUT /api/projects/{project_id}` - Update project
- `DELETE /api/projects/{project_id}` - Delete project

### Tasks
- `GET /api/projects/{project_id}/tasks` - Get all tasks for project
- `POST /api/projects/{project_id}/tasks` - Create new task
- `GET /api/projects/{project_id}/tasks/{task_id}` - Get specific task
- `PUT /api/projects/{project_id}/tasks/{task_id}` - Update task
- `DELETE /api/projects/{project_id}/tasks/{task_id}` - Delete task

### Gantt Charts
- `GET /api/projects/{project_id}/gantt` - Get Gantt chart data
- `POST /api/projects/{project_id}/gantt/render` - Generate Gantt chart visualization

## Data Models

### Project
```python
class ProjectItem(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    start_date: datetime
    end_date: datetime
    tasks: List[TaskItem] = []
    created_at: datetime
```

### Task
```python
class TaskItem(BaseModel):
    id: str
    project_id: str
    name: str
    description: Optional[str] = None
    start_date: datetime
    end_date: datetime
    duration: int  # in days
    progress: float = 0.0
    dependencies: List[str] = []  # List of task IDs this task depends on
    assignee: Optional[str] = None
```

## Key Features
- Create and manage multiple projects
- Add tasks with dates, duration, and dependencies
- Visual Gantt chart representation using Mermaid.js
- Task progress tracking
- Project timeline overview
- RESTful API design
- Server-side rendering with Jinja2
- Client-side interactivity with JavaScript
- Responsive web interface

## Extension Points
- Database integration (PostgreSQL/SQLite)
- User authentication and authorization
- Real-time updates via WebSockets
- Export functionality (PNG, PDF)
- Advanced Gantt features (critical path analysis)
- API versioning for future changes