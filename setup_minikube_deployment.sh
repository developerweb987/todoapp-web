#!/bin/bash

# Script to set up and deploy the todo app to Minikube
set -e  # Exit on any error

echo "🚀 Starting Minikube setup for Todo App deployment..."

# Check if minikube is installed
if ! command -v minikube &> /dev/null; then
    echo "❌ Minikube is not installed. Please install it first."
    echo "On Windows, you can use: choco install minikube kubernetes-cli helm"
    echo "Or download from: https://minikube.sigs.k8s.io/docs/start/"
    exit 1
fi

# Check if kubectl is installed
if ! command -v kubectl &> /dev/null; then
    echo "❌ kubectl is not installed. Please install it first."
    exit 1
fi

# Check if helm is installed
if ! command -v helm &> /dev/null; then
    echo "❌ Helm is not installed. Please install it first."
    exit 1
fi

# Start Minikube with sufficient resources
echo "🔄 Starting Minikube cluster..."
minikube start --cpus=2 --memory=4g --disk-size=10g

# Enable ingress addon for potential external access
minikube addons enable ingress

# Build Docker images
echo "🏗️ Building Docker images..."

# Build backend image
if [ -f "docker/backend/Dockerfile" ]; then
    echo "Building backend image..."
    docker build -t todo-backend:latest docker/backend/.
else
    echo "❌ Backend Dockerfile not found!"
    exit 1
fi

# Build frontend image
if [ -f "docker/frontend/Dockerfile" ]; then
    echo "Building frontend image..."
    docker build -t todo-frontend:latest docker/frontend/.
else
    echo "❌ Frontend Dockerfile not found!"
    exit 1
fi

# Load images into minikube
echo "🚚 Loading Docker images into Minikube..."
minikube image load todo-backend:latest
minikube image load todo-frontend:latest

# Verify images are loaded
echo "🔍 Verifying images in Minikube..."
minikube ssh docker images | grep todo

echo "✅ Images loaded successfully!"

# Deploy using the existing deploy script
echo "📦 Deploying application to Minikube..."
chmod +x deploy_to_k8s.sh
./deploy_to_k8s.sh

# Show deployment status
echo "📊 Checking deployment status..."
kubectl get pods -n todo-chatbot
kubectl get services -n todo-chatbot

# Show how to access the application
echo "🌐 Access the application:"
echo "Frontend: Run 'minikube service todo-chatbot-release-frontend-svc --namespace todo-chatbot --url'"
echo "Backend: Run 'minikube service todo-chatbot-release-backend-svc --namespace todo-chatbot --url'"

echo ""
echo "🎉 Minikube deployment completed successfully!"
echo ""
echo "💡 Tips:"
echo "- To stop Minikube: minikube stop"
echo "- To delete the cluster: minikube delete"
echo "- To open dashboard: minikube dashboard"
echo "- To see logs: kubectl logs -n todo-chatbot -l app=backend"
echo "                kubectl logs -n todo-chatbot -l app=frontend"