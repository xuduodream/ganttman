/**
 * Ganttman - JavaScript for interactive functionality
 */

class GanttmanApp {
    constructor() {
        this.currentTab = 'dashboard';
        this.currentProjectId = null;
        this.init();
    }

    init() {
        this.bindEvents();
        this.loadProjects();
        this.setupMermaid();
    }

    bindEvents() {
        // Tab navigation
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                this.switchTab(e.target.dataset.tab);
            });
        });

        // Create project form
        const createProjectForm = document.getElementById('create-project-form');
        if (createProjectForm) {
            createProjectForm.addEventListener('submit', (e) => {
                e.preventDefault();
                this.createProject();
            });
        }

        // Task form
        const taskForm = document.getElementById('task-form');
        if (taskForm) {
            taskForm.addEventListener('submit', (e) => {
                e.preventDefault();
                this.createOrUpdateTask();
            });
        }

        // Project selector for Gantt chart
        const projectSelect = document.getElementById('project-select');
        if (projectSelect) {
            projectSelect.addEventListener('change', (e) => {
                this.currentProjectId = e.target.value;
            });
        }

        // Render Gantt button
        const renderBtn = document.getElementById('render-btn');
        if (renderBtn) {
            renderBtn.addEventListener('click', () => {
                this.renderGanttChart();
            });
        }
    }

    switchTab(tabName) {
        // Update active tab
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.classList.remove('active');
        });
        document.querySelector(`[data-tab="${tabName}"]`).classList.add('active');

        // Update active content
        document.querySelectorAll('.tab-content').forEach(content => {
            content.classList.remove('active');
        });
        document.getElementById(tabName).classList.add('active');

        this.currentTab = tabName;

        // Update project selector if on Gantt tab
        if (tabName === 'gantt') {
            this.updateProjectSelector();
        }
    }

    async loadProjects() {
        try {
            const response = await fetch('/api/projects');
            if (response.ok) {
                const projects = await response.json();
                this.renderProjects(projects);
                this.updateProjectSelector();
            }
        } catch (error) {
            console.error('Error loading projects:', error);
            this.showNotification('Error loading projects', 'error');
        }
    }

    renderProjects(projects) {
        const projectsGrid = document.querySelector('.projects-grid');
        if (!projectsGrid) return;

        if (projects.length === 0) {
            projectsGrid.innerHTML = `
                <div class="empty-state">
                    <i class="fas fa-folder-open fa-3x"></i>
                    <h3>No projects yet</h3>
                    <p>Create your first project to get started</p>
                    <button class="btn btn-primary" onclick="ganttmanApp.showCreateProjectModal()">
                        <i class="fas fa-plus"></i> Create Project
                    </button>
                </div>
            `;
            return;
        }

        projectsGrid.innerHTML = projects.map(project => {
            const projectTasks = this.getProjectTasks(project.id);
            const completedTasks = projectTasks.filter(task => task.progress >= 1.0).length;
            const totalTasks = projectTasks.length;
            const progressPercentage = totalTasks > 0 ? (completedTasks / totalTasks) * 100 : 0;

            return `
                <div class="project-card">
                    <div class="project-header">
                        <h3>${project.name}</h3>
                        <div class="project-actions">
                            <button class="btn-icon" onclick="ganttmanApp.editProject('${project.id}')">
                                <i class="fas fa-edit"></i>
                            </button>
                            <button class="btn-icon" onclick="ganttmanApp.deleteProject('${project.id}')">
                                <i class="fas fa-trash"></i>
                            </button>
                        </div>
                    </div>
                    <p class="project-description">${project.description || 'No description'}</p>
                    <div class="project-meta">
                        <div class="meta-row">
                            <i class="fas fa-calendar"></i>
                            <span>${this.formatDate(project.start_date)} - ${this.formatDate(project.end_date)}</span>
                        </div>
                        <div class="meta-row">
                            <i class="fas fa-tasks"></i>
                            <span>${projectTasks.length} tasks</span>
                        </div>
                    </div>
                    <div class="project-progress">
                        <div class="progress-bar">
                            <div class="progress-fill" style="width: ${progressPercentage}%"></div>
                        </div>
                    </div>
                    <div class="project-footer">
                        <button class="btn btn-secondary" onclick="ganttmanApp.openProjectTasks('${project.id}')">
                            <i class="fas fa-tasks"></i> View Tasks
                        </button>
                        <button class="btn btn-primary" onclick="ganttmanApp.openProjectGantt('${project.id}')">
                            <i class="fas fa-chart-gantt"></i> View Gantt
                        </button>
                    </div>
                </div>
            `;
        }).join('');
    }

    updateProjectSelector() {
        const projectSelect = document.getElementById('project-select');
        if (!projectSelect) return;

        projectSelect.innerHTML = '<option value="">Select a project...</option>';

        // This would need to be populated from the server
        // For now, we'll use the current project data
        const projects = Object.values(window.ganttmanProjects || {});
        projects.forEach(project => {
            const option = document.createElement('option');
            option.value = project.id;
            option.textContent = project.name;
            projectSelect.appendChild(option);
        });
    }

    async createProject() {
        const form = document.getElementById('create-project-form');
        const formData = new FormData(form);

        const project = {
            id: this.generateId(),
            name: formData.get('name'),
            description: formData.get('description') || null,
            start_date: formData.get('start_date'),
            end_date: formData.get('end_date'),
            created_at: new Date().toISOString()
        };

        // Convert string dates to Date objects
        project.start_date = new Date(project.start_date);
        project.end_date = new Date(project.end_date);

        try {
            const response = await fetch('/api/projects', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(project)
            });

            if (response.ok) {
                const createdProject = await response.json();
                this.showNotification('Project created successfully!', 'success');
                form.reset();
                this.loadProjects();
                this.closeModal('create-project-modal');
            } else {
                const error = await response.json();
                throw new Error(error.detail || 'Failed to create project');
            }
        } catch (error) {
            console.error('Error creating project:', error);
            this.showNotification(error.message || 'Error creating project', 'error');
        }
    }

    async createOrUpdateTask() {
        const form = document.getElementById('task-form');
        const formData = new FormData(form);

        const task = {
            id: formData.get('id') || this.generateId(),
            project_id: formData.get('project_id'),
            name: formData.get('name'),
            description: formData.get('description') || null,
            start_date: formData.get('start_date'),
            end_date: formData.get('end_date'),
            progress: parseFloat(formData.get('progress')) / 100,
            assignee: formData.get('assignee') || null
        };

        // Convert string dates to Date objects
        task.start_date = new Date(task.start_date);
        task.end_date = new Date(task.end_date);
        task.duration = Math.ceil((task.end_date - task.start_date) / (1000 * 60 * 60 * 24));

        try {
            const url = task.id && document.getElementById('task-project-id').value ?
                `/api/projects/${task.project_id}/tasks/${task.id}` :
                `/api/projects/${task.project_id}/tasks`;

            const response = await fetch(url, {
                method: task.id ? 'PUT' : 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(task)
            });

            if (response.ok) {
                const createdTask = await response.json();
                this.showNotification('Task saved successfully!', 'success');
                form.reset();
                this.closeModal('task-modal');
                this.loadProjects();
            } else {
                const error = await response.json();
                throw new Error(error.detail || 'Failed to save task');
            }
        } catch (error) {
            console.error('Error saving task:', error);
            this.showNotification(error.message || 'Error saving task', 'error');
        }
    }

    async renderGanttChart() {
        const projectId = this.currentProjectId;
        if (!projectId) {
            this.showNotification('Please select a project', 'warning');
            return;
        }

        try {
            const response = await fetch(`/api/projects/${projectId}/gantt/render`);
            if (response.ok) {
                const data = await response.json();
                this.renderMermaidChart(data.chart);
            } else {
                throw new Error('Failed to render chart');
            }
        } catch (error) {
            console.error('Error rendering Gantt chart:', error);
            this.showNotification('Error rendering chart', 'error');
        }
    }

    renderMermaidChart(mermaidSyntax) {
        const chartContainer = document.getElementById('gantt-chart');
        if (!chartContainer) return;

        // Clear placeholder
        chartContainer.innerHTML = '';

        // Create chart element
        const chartElement = document.createElement('div');
        chartElement.className = 'mermaid';
        chartElement.innerHTML = mermaidSyntax;
        chartContainer.appendChild(chartElement);

        // Render the chart
        mermaid.run({
            nodes: [chartElement]
        });
    }

    showCreateProjectModal() {
        this.openModal('create-project-modal');
        // Set default dates
        const now = new Date();
        const tomorrow = new Date(now.getTime() + 24 * 60 * 60 * 1000);
        document.getElementById('project-start-date').value = now.toISOString().slice(0, 16);
        document.getElementById('project-end-date').value = tomorrow.toISOString().slice(0, 16);
    }

    openModal(modalId) {
        const modal = document.getElementById(modalId);
        if (modal) {
            modal.classList.add('show');
            // Focus first input
            setTimeout(() => {
                const firstInput = modal.querySelector('input, textarea');
                if (firstInput) firstInput.focus();
            }, 100);
        }
    }

    closeModal(modalId) {
        const modal = document.getElementById(modalId);
        if (modal) {
            modal.classList.remove('show');
        }
    }

    generateId() {
        return 'id-' + Math.random().toString(36).substr(2, 9);
    }

    formatDate(dateString) {
        const date = new Date(dateString);
        return date.toLocaleDateString('en-US', {
            year: 'numeric',
            month: 'short',
            day: 'numeric'
        });
    }

    showNotification(message, type = 'info') {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;
        notification.innerHTML = `
            <div class="notification-content">
                <i class="fas ${this.getNotificationIcon(type)}"></i>
                <span>${message}</span>
            </div>
            <button class="notification-close">
                <i class="fas fa-times"></i>
            </button>
        `;

        // Style the notification
        Object.assign(notification.style, {
            position: 'fixed',
            top: '20px',
            right: '20px',
            padding: '1rem 1.5rem',
            borderRadius: 'var(--radius)',
            boxShadow: 'var(--shadow-lg)',
            zIndex: '2000',
            maxWidth: '400px',
            animation: 'slideIn 0.3s ease-out',
            background: type === 'success' ? 'var(--success-color)' :
                        type === 'error' ? 'var(--danger-color)' :
                        type === 'warning' ? 'var(--warning-color)' : 'var(--primary-color)',
            color: 'white'
        });

        // Add styles
        const style = document.createElement('style');
        style.textContent = `
            .notification-content {
                display: flex;
                align-items: center;
                gap: 0.75rem;
                font-weight: 500;
            }
            .notification-close {
                background: none;
                border: none;
                color: white;
                cursor: pointer;
                padding: 0.25rem;
                margin-left: 0.5rem;
                opacity: 0.8;
            }
            .notification-close:hover {
                opacity: 1;
            }
            @keyframes slideIn {
                from { transform: translateX(100%); opacity: 0; }
                to { transform: translateX(0); opacity: 1; }
            }
        `;
        document.head.appendChild(style);

        // Add to document
        document.body.appendChild(notification);

        // Close button
        const closeBtn = notification.querySelector('.notification-close');
        closeBtn.addEventListener('click', () => {
            notification.remove();
        });

        // Auto remove after 5 seconds
        setTimeout(() => {
            if (notification.parentNode) {
                notification.remove();
            }
        }, 5000);
    }

    getNotificationIcon(type) {
        switch (type) {
            case 'success': return 'fa-check-circle';
            case 'error': return 'fa-exclamation-circle';
            case 'warning': return 'fa-exclamation-triangle';
            default: return 'fa-info-circle';
        }
    }

    setupMermaid() {
        if (typeof mermaid !== 'undefined') {
            mermaid.initialize({
                startOnLoad: true,
                theme: 'default',
                gantt: {
                    barHeight: 20,
                    barGap: 4,
                    fontSize: 11,
                    fontFamily: 'monospace',
                    topPadding: 50,
                    leftPadding: 150
                }
            });
        }
    }

    // Project management methods
    editProject(projectId) {
        // Implementation for editing project
        console.log('Edit project:', projectId);
    }

    deleteProject(projectId) {
        if (confirm('Are you sure you want to delete this project? This action cannot be undone.')) {
            fetch(`/api/projects/${projectId}`, {
                method: 'DELETE'
            }).then(response => {
                if (response.ok) {
                    this.showNotification('Project deleted successfully!', 'success');
                    this.loadProjects();
                } else {
                    throw new Error('Failed to delete project');
                }
            }).catch(error => {
                console.error('Error deleting project:', error);
                this.showNotification('Error deleting project', 'error');
            });
        }
    }

    openProjectTasks(projectId) {
        // Navigate to project tasks page or show task modal
        window.location.href = `/project/${projectId}`;
    }

    openProjectGantt(projectId) {
        // Set current project and switch to Gantt tab
        this.currentProjectId = projectId;
        this.switchTab('gantt');
        this.renderGanttChart();
    }

    getProjectTasks(projectId) {
        // This would normally come from the server
        // For now, return empty array
        return [];
    }
}

// Initialize the app when DOM is loaded
let ganttmanApp;
document.addEventListener('DOMContentLoaded', () => {
    ganttmanApp = new GanttmanApp();
});

// Make it globally accessible for inline event handlers
window.ganttmanApp = ganttmanApp;

// Utility functions
function showCreateProjectModal() {
    ganttmanApp.showCreateProjectModal();
}

function closeModal(modalId) {
    ganttmanApp.closeModal(modalId);
}

function editProject(projectId) {
    ganttmanApp.editProject(projectId);
}

function deleteProject(projectId) {
    ganttmanApp.deleteProject(projectId);
}