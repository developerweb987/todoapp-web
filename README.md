# AI-Powered Todo Chatbot - Kubernetes Deployment

An AI-powered todo application that allows users to manage their tasks using natural language commands. The system uses OpenAI's API with Model Context Protocol (MCP) tools to provide intelligent task management capabilities. This project includes comprehensive Kubernetes deployment capabilities with Helm charts for easy orchestration.

## Features

- Natural language task management (add, complete, list, update, delete tasks)
- AI-powered chat interface that understands todo commands
- MCP (Model Context Protocol) tools for standardized AI interactions
- Persistent conversation state across sessions
- Secure user authentication and data isolation
- Modern web interface with real-time chat
- Task organization with priorities, due dates, and status tracking
- User registration and authentication
- Create, read, update, and delete personal todo tasks
- Mark tasks as complete/incomplete
- Data isolation between users
- Responsive web interface
- **NEW**: Kubernetes native deployment with Helm charts
- **NEW**: Containerized microservices architecture
- **NEW**: Scalable deployment with configurable resources

## Tech Stack

### Backend
- **Framework**: FastAPI (Python)
- **ORM**: SQLModel
- **Database**: PostgreSQL/SQLite (configurable)
- **Authentication**: JWT tokens with middleware

### Frontend
- **Framework**: Next.js 14+ with App Router
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **API Client**: Axios with interceptors

### Infrastructure
- **Containerization**: Docker
- **Orchestration**: Kubernetes
- **Package Manager**: Helm
- **Local Cluster**: Minikube
- **CI/CD Ready**: Production-ready deployment configuration

## Quick Start with Kubernetes (Minikube)

### Prerequisites
- [Docker](https://docs.docker.com/get-docker/)
- [Minikube](https://minikube.sigs.k8s.io/docs/start/)
- [kubectl](https://kubernetes.io/docs/tasks/tools/)
- [Helm](https://helm.sh/docs/intro/install/)

### Automated Deployment

For Windows:
```cmd
setup_minikube_deployment.bat
```

For Linux/macOS:
```bash
chmod +x setup_minikube_deployment.sh
./setup_minikube_deployment.sh
```

### Manual Deployment

1. Start Minikube:
```bash
minikube start --cpus=2 --memory=4g --disk-size=10g
minikube addons enable ingress
```

2. Build Docker images:
```bash
docker build -t todo-backend:latest docker/backend/.
docker build -t todo-frontend:latest docker/frontend/.
```

3. Load images into Minikube:
```bash
minikube image load todo-backend:latest
minikube image load todo-frontend:latest
```

4. Deploy with Helm:
```bash
./deploy_to_k8s.sh
```

### Accessing the Application

After deployment, access the application:

```bash
# Get frontend URL
minikube service todo-chatbot-release-frontend-svc --namespace todo-chatbot --url

# Get backend URL (API)
minikube service todo-chatbot-release-backend-svc --namespace todo-chatbot --url
```

Or use port forwarding:
```bash
kubectl port-forward svc/todo-chatbot-release-frontend-svc 3000:3000 -n todo-chatbot
kubectl port-forward svc/todo-chatbot-release-backend-svc 8000:8000 -n todo-chatbot
```

## Traditional Development Setup

### Prerequisites
- Node.js 18+
- Python 3.11+

### Backend Setup
1. Navigate to the backend directory: `cd backend`
2. Install dependencies: `pip install -r requirements.txt`
3. Set up environment variables (see `.env.example` below)
4. Initialize the database: `python init_db.py`
5. Run the application: `uvicorn src.main:app --reload`

### Frontend Setup
1. Navigate to the frontend directory: `cd frontend`
2. Install dependencies: `npm install`
3. Set up environment variables (see `.env.local.example` below)
4. Run the development server: `npm run dev`

### Environment Variables

#### Backend (.env)
```env
DATABASE_URL=sqlite:///./todo_app_local.db
SECRET_KEY=your-super-secret-jwt-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
OPENAI_API_KEY=your_openai_api_key_here
```

#### Frontend (.env.local)
```env
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register a new user
- `POST /api/auth/login` - Log in an existing user

### Todo Operations
- `GET /api/todos` - Get all todos for the authenticated user
- `POST /api/todos` - Create a new todo
- `GET /api/todos/{id}` - Get a specific todo
- `PUT /api/todos/{id}` - Update a specific todo
- `PATCH /api/todos/{id}/complete` - Toggle completion status
- `DELETE /api/todos/{id}` - Delete a specific todo

### Chat Operations
- `POST /api/v1/chat/` - Send a message to the AI assistant
- `GET /api/v1/chat/{conversation_id}` - Get a specific conversation
- `GET /api/v1/chat/user/{user_id}` - Get all conversations for a user

## Kubernetes Deployment Details

### Architecture

The Kubernetes deployment consists of:

- **Backend Service**: FastAPI application serving the API on port 8000
- **Frontend Service**: Next.js application serving the UI on port 3000
- **Database**: SQLite database (configurable for PostgreSQL in production)
- **Load Balancer**: Services exposing applications via NodePort
- **Resource Management**: Configurable CPU and memory limits/requests
- **Scalability**: Configurable replica counts for high availability

### Helm Chart Configuration

Located at `helm/todo-chatbot/`, the chart includes:

- `Chart.yaml` - Helm chart metadata
- `values.yaml` - Default configuration values
- `templates/backend-deployment.yaml` - Backend deployment and service
- `templates/frontend-deployment.yaml` - Frontend deployment and service

### Customization

Modify `helm/todo-chatbot/values.yaml` to customize:

```yaml
backend:
  image:
    repository: todo-backend
    tag: latest
    pullPolicy: IfNotPresent
  service:
    type: NodePort
    port: 8000
  replicas: 2  # Scale as needed
  resources:
    limits:
      cpu: 500m
      memory: 512Mi
    requests:
      cpu: 250m
      memory: 256Mi

frontend:
  image:
    repository: todo-frontend
    tag: latest
    pullPolicy: IfNotPresent
  service:
    type: NodePort
    port: 3000
  replicas: 2  # Scale as needed
  resources:
    limits:
      cpu: 300m
      memory: 256Mi
    requests:
      cpu: 150m
      memory: 128Mi
```

## Architecture

The application follows a clean architecture with:

- **Models** in `backend/src/models/` - Define data structures (Task, Conversation, Message)
- **Services** in `backend/src/services/` - Business logic (Agent service, MCP tools, Conversation service)
- **MCP Tools** in `backend/src/services/mcp_tools/` - Standardized AI interaction tools (add_task, list_tasks, complete_task, etc.)
- **API Routes** in `backend/src/api/` - Expose functionality via REST endpoints
- **Chat API** in `backend/src/api/v1/chat.py` - Natural language processing endpoints
- **Middleware** in `backend/src/middleware/` - Handle authentication and authorization
- **Components** in `frontend/src/components/` - Reusable UI elements
- **Pages** in `frontend/src/app/` - Define application routes and views
- **Chat Interface** in `frontend/src/components/ChatInterface.jsx` - AI-powered chat UI

## Security

- JWT tokens for authentication
- User-based authorization to ensure data isolation
- Password hashing with bcrypt
- Input validation and sanitization
- Kubernetes network policies (configurable)
- Container security best practices

## Development

This project was generated using the Spec-Driven Development methodology with Claude Code. All features are traceable to specifications in the `specs/` directory.

## Troubleshooting

Refer to [TROUBLESHOOTING_K8S.md](TROUBLESHOOTING_K8S.md) for common issues and solutions with Kubernetes deployment.

### Frontend Build Issues

If you encounter frontend build errors during Docker image creation, the Dockerfile has been updated with:
- Proper build dependencies for Alpine Linux (libc6-compat, python3, make, g++)
- Installation of all dependencies (including dev dependencies needed for build)
- Environment variables required during build time
- Optimized multi-stage build process

## Project Structure

```
├── backend/                 # FastAPI backend application
├── frontend/                # Next.js frontend application
├── docker/                  # Dockerfiles for both services
├── helm/                    # Helm charts for Kubernetes deployment
│   └── todo-chatbot/        # Main Helm chart
├── deploy_to_k8s.sh         # Deployment script
├── setup_minikube_deployment.sh  # Minikube setup script
├── setup_minikube_deployment.bat # Windows batch script
├── MINIKUBE_DEPLOYMENT.md   # Detailed deployment guide
└── TROUBLESHOOTING_K8S.md   # Troubleshooting guide
```

## License

MIT