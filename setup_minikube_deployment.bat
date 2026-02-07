@echo off
setlocal enabledelayedexpansion

echo 🚀 Starting Minikube setup for Todo App deployment...

REM Check if minikube is installed
where minikube >nul 2>nul
if errorlevel 1 (
    echo ❌ Minikube is not installed. Please install it first.
    echo On Windows, you can use: choco install minikube kubernetes-cli helm
    echo Or download from: https://minikube.sigs.k8s.io/docs/start/
    exit /b 1
)

REM Check if kubectl is installed
where kubectl >nul 2>nul
if errorlevel 1 (
    echo ❌ kubectl is not installed. Please install it first.
    exit /b 1
)

REM Check if helm is installed
where helm >nul 2>nul
if errorlevel 1 (
    echo ❌ Helm is not installed. Please install it first.
    exit /b 1
)

REM Start Minikube with sufficient resources
echo 🔄 Starting Minikube cluster...
minikube start --cpus=2 --memory=4g --disk-size=10g

REM Enable ingress addon for potential external access
minikube addons enable ingress

REM Build Docker images
echo 🏗️ Building Docker images...

REM Check if backend Dockerfile exists
if exist "docker\backend\Dockerfile" (
    echo Building backend image...
    docker build -t todo-backend:latest docker/backend/.
) else (
    echo ❌ Backend Dockerfile not found!
    exit /b 1
)

REM Check if frontend Dockerfile exists
if exist "docker\frontend\Dockerfile" (
    echo Building frontend image...
    docker build -t todo-frontend:latest docker/frontend/.
) else (
    echo ❌ Frontend Dockerfile not found!
    exit /b 1
)

REM Load images into minikube
echo 🚚 Loading Docker images into Minikube...
minikube image load todo-backend:latest
minikube image load todo-frontend:latest

REM Verify images are loaded
echo 🔍 Verifying images in Minikube...
for /f "tokens=*" %%i in ('minikube ssh docker images ^| findstr todo') do (
    echo %%i
)

echo ✅ Images loaded successfully!

REM Deploy using the existing deploy script
echo 📦 Deploying application to Minikube...
call deploy_to_k8s.sh

REM Show deployment status
echo 📊 Checking deployment status...
kubectl get pods -n todo-chatbot
kubectl get services -n todo-chatbot

REM Show how to access the application
echo 🌐 Access the application:
echo Frontend: Run 'minikube service todo-chatbot-release-frontend-svc --namespace todo-chatbot --url'
echo Backend: Run 'minikube service todo-chatbot-release-backend-svc --namespace todo-chatbot --url'

echo.
echo 🎉 Minikube deployment completed successfully!
echo.
echo 💡 Tips:
echo - To stop Minikube: minikube stop
echo - To delete the cluster: minikube delete
echo - To open dashboard: minikube dashboard
echo - To see logs: kubectl logs -n todo-chatbot -l app=backend
echo               kubectl logs -n todo-chatbot -l app=frontend