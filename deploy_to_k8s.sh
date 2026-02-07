#!/bin/bash

echo "Waiting for Kubernetes cluster to be ready..."

# Wait for cluster to be ready
while ! kubectl cluster-info &> /dev/null; do
    echo "Waiting for cluster to be available..."
    sleep 5
done

echo "Cluster is ready!"

# Determine cluster type and load images accordingly
if command -v kind &> /dev/null && kubectl config current-context | grep -q kind; then
    echo "Detected Kind cluster, loading Docker images..."
    kind load docker-image todo-backend:latest --name todo-cluster || echo "Warning: Could not load backend image into Kind"
    kind load docker-image todo-frontend:latest --name todo-cluster || echo "Warning: Could not load frontend image into Kind"
elif command -v minikube &> /dev/null && kubectl config current-context | grep -q minikube; then
    echo "Detected Minikube cluster, images should already be loaded..."
    # For Minikube, images are typically pre-loaded using 'minikube image load'
else
    echo "Using generic Kubernetes cluster, assuming images are available..."
fi

# Create namespace
echo "Creating namespace..."
kubectl create namespace todo-chatbot --dry-run=client -o yaml | kubectl apply -f -

# Install Helm chart
echo "Installing Helm chart..."
helm install todo-chatbot-release helm/todo-chatbot/ --namespace todo-chatbot --create-namespace

# Wait for deployments to be ready
echo "Waiting for deployments to be ready..."
kubectl rollout status deployment/todo-chatbot-release-backend --namespace todo-chatbot --timeout=300s
kubectl rollout status deployment/todo-chatbot-release-frontend --namespace todo-chatbot --timeout=300s

# Show services
echo "Services created:"
kubectl get svc -n todo-chatbot

# Show pods
echo "Pods running:"
kubectl get pods -n todo-chatbot

echo "Deployment completed successfully!"
echo "Access the application:"
echo "- Frontend: Use 'minikube service todo-chatbot-release-frontend-svc --namespace todo-chatbot' or port forward"
echo "- Backend: Use 'minikube service todo-chatbot-release-backend-svc --namespace todo-chatbot' or port forward"