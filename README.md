# Ganttman

A modern FastAPI web application for creating and managing Gantt charts. Built with FastAPI, featuring both REST API and an intuitive web interface for project management.

## Features

### 🚀 Core Functionality
- **Project Management**: Create, edit, and delete projects with detailed information
- **Task Management**: Add tasks with dates, duration, dependencies, and progress tracking
- **Gantt Chart Visualization**: Interactive Gantt charts using Mermaid.js
- **RESTful API**: Complete API for programmatic access and integration
- **Web Interface**: Modern, responsive UI with gradient styling and smooth animations

### 🎨 UI Features
- **Modern Design**: Clean interface with gradients and subtle animations
- **Responsive Layout**: Works seamlessly on desktop and mobile devices
- **Interactive Charts**: Dynamic Gantt chart rendering with real-time updates
- **Form Validation**: Client-side validation with user-friendly error messages
- **Modal Dialogs**: Smooth modal interactions for creating and editing items

### 🔧 Technical Features
- **FastAPI Backend**: High-performance Python web framework
- **In-Memory Storage**: Efficient data management (easily extendable to database)
- **Jinja2 Templates**: Server-side rendering for optimal performance
- **Mermaid.js Integration**: Lightweight Gantt chart visualization
- **Pydantic Models**: Type-safe data validation and serialization

## Quick Start

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Installation

1. **Clone or create the project directory:**
   ```bash
   mkdir ganttman && cd ganttman
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application:**
   ```bash
   uvicorn main:app --reload --host=0.0.0.0 --port=8000
   ```

4. **Access the application:**
   - Web Interface: http://localhost:8000
   - API Documentation: http://localhost:8000/docs
   - Alternative API Docs: http://localhost:8000/redoc

## API Documentation

### Projects Endpoints

#### Get All Projects
```http
GET /api/projects
```
Returns a list of all projects.

**Response:**
```json
[
  {
    "id": "project-123",
    "name": "Website Redesign",
    "description": "Complete redesign of company website",
    "start_date": "2024-01-01T00:00:00",
    "end_date": "2024-03-31T00:00:00",
    "tasks": [],
    "created_at": "2024-01-01T00:00:00"
  }
]
```

#### Create Project
```http
POST /api/projects
```
Creates a new project.

**Request Body:**
```json
{
  "id": "project-123",
  "name": "Website Redesign",
  "description": "Complete redesign of company website",
  "start_date": "2024-01-01T00:00:00",
  "end_date": "2024-03-31T00:00:00"
}
```

#### Get Specific Project
```http
GET /api/projects/{project_id}
```
Returns details of a specific project.

#### Update Project
```http
PUT /api/projects/{project_id}
```
Updates an existing project.

#### Delete Project
```http
DELETE /api/projects/{project_id}
```
Deletes a project and all its associated tasks.

### Tasks Endpoints

#### Get Project Tasks
```http
GET /api/projects/{project_id}/tasks
```
Returns all tasks for a specific project.

#### Create Task
```http
POST /api/projects/{project_id}/tasks
```
Creates a new task for a project.

**Request Body:**
```json
{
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
```

#### Get Specific Task
```http
GET /api/projects/{project_id}/tasks/{task_id}
```
Returns details of a specific task.

#### Update Task
```http
PUT /api/projects/{project_id}/tasks/{task_id}
```
Updates an existing task.

#### Delete Task
```http
DELETE /api/projects/{project_id}/tasks/{task_id}
```
Deletes a specific task.

### Gantt Chart Endpoints

#### Get Gantt Data
```http
GET /api/projects/{project_id}/gantt
```
Returns data formatted for Gantt chart visualization.

#### Render Gantt Chart
```http
POST /api/projects/{project_id}/gantt/render
```
Generates Mermaid.js Gantt chart syntax.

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

## Project Structure

```
ganttman/
├── main.py                 # FastAPI application entry point
├── pyproject.toml         # Project configuration
├── requirements.txt       # Python dependencies
├── README.md              # This file
├── CLAUDE.md             # Development guide
├── templates/
│   └── index.html         # Main web interface
├── static/
│   ├── css/
│   │   └── style.css      # Modern styling with gradients
│   └── js/
│       └── main.js        # Interactive functionality
└── tests/                 # Test files (create as needed)
```

## Development

### Running in Development Mode
```bash
uvicorn main:app --reload --host=0.0.0.0 --port=8000
```

### Code Quality
```bash
# Install development dependencies
pip install black flake8 pytest

# Format code
black .

# Lint code
flake8 .

# Run tests
pytest
```

### Adding Tests
Create test files in the `tests/` directory:

```python
# tests/test_main.py
import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_read_root():
    response = client.get("/")
    assert response.status_code == 200

def test_create_project():
    project_data = {
        "id": "test-project",
        "name": "Test Project",
        "start_date": "2024-01-01T00:00:00",
        "end_date": "2024-12-31T00:00:00"
    }
    response = client.post("/api/projects", json=project_data)
    assert response.status_code == 201
```

## Deployment

### Production Deployment
For production deployment, consider:

1. **Database Integration**: Replace in-memory storage with PostgreSQL or SQLite
2. **Environment Variables**: Use for configuration
3. **Process Manager**: Use Gunicorn with Uvicorn workers
4. **Reverse Proxy**: Use Nginx or Traefik

### Docker Deployment
Create a `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:
```bash
docker build -t ganttman .
docker run -p 8000:8000 ganttman
```

## Extending the Application

### Adding Database Support
Replace in-memory storage with a real database:

1. **SQLAlchemy Integration**:
   ```python
   from sqlalchemy import create_engine, Column, Integer, String
   from sqlalchemy.ext.declarative import declarative_base
   ```

2. **Database Models**:
   ```python
   class Project(Base):
       __tablename__ = 'projects'
       id = Column(Integer, primary_key=True)
       name = Column(String, nullable=False)
       # ... other fields
   ```

3. **Dependency Injection**:
   ```python
   def get_db():
       db = SessionLocal()
       try:
           yield db
       finally:
           db.close()
   ```

### Adding Authentication
Implement user authentication:

1. **JWT Authentication**:
   ```python
   from fastapi.security import OAuth2PasswordBearer
   from jose import jwt
   ```

2. **User Management**:
   ```python
   class User(BaseModel):
       username: str
       email: str
       disabled: bool = False
   ```

### Real-time Updates
Add WebSocket support for live updates:

```python
from fastapi import WebSocket, WebSocketDisconnect

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            # Handle real-time updates
    except WebSocketDisconnect:
        pass
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- **FastAPI**: High-performance Python web framework
- **Mermaid.js**: Lightweight charting library
- **Font Awesome**: Icon library
- **Modern CSS Techniques**: Gradient backgrounds and animations

## Support

For support and questions:
- Create an issue on GitHub
- Check the CLAUDE.md file for development guidance
- Review the API documentation at `/docs`