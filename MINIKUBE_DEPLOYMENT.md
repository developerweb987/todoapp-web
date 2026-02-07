# Minikube Deployment Guide for Todo App

This guide provides instructions for deploying the Todo application to a local Minikube Kubernetes cluster.

## Prerequisites

Before starting the deployment, ensure you have the following tools installed:

- [Minikube](https://minikube.sigs.k8s.io/docs/start/) - Local Kubernetes cluster
- [kubectl](https://kubernetes.io/docs/tasks/tools/) - Kubernetes command-line tool
- [Helm](https://helm.sh/docs/intro/install/) - Kubernetes package manager
- [Docker](https://docs.docker.com/get-docker/) - Container runtime
- Git - Version control system

### Installing Prerequisites on Windows

```bash
# Using Chocolatey
choco install minikube kubernetes-cli helm docker-desktop git

# Or download directly from the respective websites
```

## Quick Start

### Automated Deployment

The easiest way to deploy is using the provided setup script:

**On Linux/macOS:**
```bash
chmod +x setup_minikube_deployment.sh
./setup_minikube_deployment.sh
```

**On Windows:**
```cmd
setup_minikube_deployment.bat
```

## Manual Deployment Steps

### 1. Start Minikube

```bash
# Start Minikube with adequate resources
minikube start --cpus=2 --memory=4g --disk-size=10g

# Enable ingress addon (optional, for external access)
minikube addons enable ingress
```

### 2. Build Docker Images

```bash
# Build backend image
docker build -t todo-backend:latest docker/backend/.

# Build frontend image
docker build -t todo-frontend:latest docker/frontend/.
```

### 3. Load Images into Minikube

```bash
# Load images into the Minikube VM
minikube image load todo-backend:latest
minikube image load todo-frontend:latest
```

### 4. Deploy Using Helm

```bash
# Create namespace
kubectl create namespace todo-chatbot --dry-run=client -o yaml | kubectl apply -f -

# Install Helm chart
helm install todo-chatbot-release helm/todo-chatbot/ --namespace todo-chatbot --create-namespace
```

### 5. Verify Deployment

```bash
# Check pods status
kubectl get pods -n todo-chatbot

# Check services
kubectl get svc -n todo-chatbot

# Check deployments
kubectl get deployments -n todo-chatbot
```

## Accessing the Application

### Using Minikube Service Command

```bash
# Get frontend URL
minikube service todo-chatbot-release-frontend-svc --namespace todo-chatbot --url

# Get backend URL
minikube service todo-chatbot-release-backend-svc --namespace todo-chatbot --url
```

### Using Port Forwarding

```bash
# Forward frontend port
kubectl port-forward svc/todo-chatbot-release-frontend-svc 3000:3000 -n todo-chatbot

# Forward backend port
kubectl port-forward svc/todo-chatbot-release-backend-svc 8000:8000 -n todo-chatbot
```

Then access:
- Frontend: http://localhost:3000
- Backend: http://localhost:8000 (API documentation at /docs)

## Monitoring and Logs

### View Pod Logs

```bash
# View backend logs
kubectl logs -n todo-chatbot -l app=backend -f

# View frontend logs
kubectl logs -n todo-chatbot -l app=frontend -f
```

### Get Detailed Pod Information

```bash
# Describe backend pod
kubectl describe pod -n todo-chatbot -l app=backend

# Describe frontend pod
kubectl describe pod -n todo-chatbot -l app=frontend
```

## Scaling Applications

```bash
# Scale backend deployment
kubectl scale deployment todo-chatbot-release-backend --replicas=2 -n todo-chatbot

# Scale frontend deployment
kubectl scale deployment todo-chatbot-release-frontend --replicas=2 -n todo-chatbot
```

## Updating Applications

### With New Images

1. Build new images with a new tag
2. Update the values in `helm/todo-chatbot/values.yaml`
3. Upgrade the Helm release:

```bash
helm upgrade todo-chatbot-release helm/todo-chatbot/ --namespace todo-chatbot
```

## Frontend Build Specifics

The frontend Dockerfile has been optimized to handle Next.js builds properly in Kubernetes:

- Includes build dependencies for Alpine Linux (libc6-compat, python3, make, g++)
- Installs all npm dependencies (including dev dependencies for build)
- Sets proper environment variables for both build and runtime
- Copies necessary configuration files during the build process

## Troubleshooting

### Common Issues

1. **Images not found**: Ensure images are loaded into Minikube using `minikube image load`
2. **Insufficient resources**: Increase Minikube resources with `--cpus` and `--memory` flags
3. **Service not accessible**: Check if the service is properly exposed and NodePorts are available
4. **Frontend build failures**: Verify the Dockerfile includes all necessary build dependencies
5. **Environment variable issues**: Check that services can communicate with each other

### Useful Commands

```bash
# Check Minikube status
minikube status

# Open Minikube dashboard
minikube dashboard

# SSH into Minikube
minikube ssh

# Check available images in Minikube
minikube ssh docker images

# Delete and recreate deployment
kubectl delete deployment todo-chatbot-release-backend -n todo-chatbot
kubectl delete deployment todo-chatbot-release-frontend -n todo-chatbot
```

### Reset Deployment

If you need to start fresh:

```bash
# Uninstall Helm release
helm uninstall todo-chatbot-release -n todo-chatbot

# Delete namespace
kubectl delete namespace todo-chatbot

# Restart Minikube (optional)
minikube delete
minikube start --cpus=2 --memory=4g --disk-size=10g
```

## Configuration

### Helm Values

The default configuration is in `helm/todo-chatbot/values.yaml`. You can override values during installation:

```bash
helm install todo-chatbot-release helm/todo-chatbot/ \
  --namespace todo-chatbot \
  --set backend.replicas=2 \
  --set frontend.replicas=2 \
  --create-namespace
```

### Custom Values File

Create a custom values file (e.g., `custom-values.yaml`) and use it:

```bash
helm install todo-chatbot-release helm/todo-chatbot/ \
  --namespace todo-chatbot \
  --values custom-values.yaml \
  --create-namespace
```

## Cleanup

To stop and remove the Minikube cluster:

```bash
# Stop the cluster
minikube stop

# Permanently delete the cluster
minikube delete
```

## Development Workflow

For development, you can use Kubernetes in development mode:

```bash
# Enable Minikube Docker daemon (to use host Docker)
eval $(minikube docker-env)

# Build images directly to Minikube Docker
docker build -t todo-backend:dev docker/backend/.
docker build -t todo-frontend:dev docker/frontend/.

# Update deployment to use dev images
kubectl set image deployment/todo-chatbot-release-backend *=todo-backend:dev -n todo-chatbot
kubectl set image deployment/todo-chatbot-release-frontend *=todo-frontend:dev -n todo-chatbot
```

## Architecture Overview

The deployment consists of:

- **Backend Service**: FastAPI application serving the API on port 8000
- **Frontend Service**: Next.js application serving the UI on port 3000
- **Database**: SQLite database (can be changed to PostgreSQL in production)
- **Load Balancer**: Services exposing applications via NodePort

Both applications are deployed as separate deployments with associated services, all managed through Helm charts for easy deployment and scaling.