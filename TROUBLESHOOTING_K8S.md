# Kubernetes Deployment Troubleshooting Guide

This guide provides solutions for common issues encountered during the Kubernetes deployment of the Todo application.

## Common Issues and Solutions

### 1. Minikube Won't Start

**Symptoms:**
- `minikube start` fails
- Timeout errors
- Driver issues

**Solutions:**
```bash
# Check if virtualization is enabled
minikube start --driver=docker  # Use Docker driver instead of VirtualBox/Hyper-V

# If using Hyper-V on Windows
minikube start --driver=hyperv

# Increase disk space and memory
minikube start --cpus=2 --memory=4g --disk-size=10g

# Reset minikube if needed
minikube delete
minikube start --cpus=2 --memory=4g --disk-size=10g
```

### 2. Images Not Found in Cluster

**Symptoms:**
- Pods stuck in `ImagePullBackOff` state
- Error message: "Failed to pull image"

**Solutions:**
```bash
# For Minikube, ensure images are loaded into the cluster
minikube image load todo-backend:latest
minikube image load todo-frontend:latest

# Verify images are in the cluster
minikube ssh docker images | grep todo

# Alternative: Build images directly in minikube's Docker environment
eval $(minikube docker-env)
docker build -t todo-backend:latest docker/backend/.
docker build -t todo-frontend:latest docker/frontend/.
```

### 3. Frontend Build Failures

**Symptoms:**
- Frontend pod fails to start
- Build errors during Docker image creation
- Environment variable issues during build
- Missing dependencies in Alpine image

**Solutions:**
```bash
# Check frontend build logs
docker build -t todo-frontend:latest docker/frontend/. 2>&1 | grep -i error

# Ensure all required build tools are available in Dockerfile
# The updated Dockerfile now includes:
# RUN apk add --no-cache libc6-compat python3 make g++

# Install all dependencies (including dev dependencies) for build
# RUN npm ci

# Make sure environment variables are available during build
# COPY frontend/.env.local ./.env.local
```

### 4. Pods Stuck in Pending State

**Symptoms:**
- Pods show `Pending` status for extended periods
- `kubectl describe pod <pod-name>` shows scheduling issues

**Solutions:**
```bash
# Check node resources
kubectl describe nodes

# Check if there are resource constraints
kubectl top nodes  # Requires metrics-server addon

# Reduce resource requests in values.yaml or temporarily remove limits
kubectl patch deployment todo-chatbot-release-backend -n todo-chatbot -p '{"spec":{"template":{"spec":{"containers":[{"name":"backend","resources":{"requests":{"cpu":"100m","memory":"128Mi"},"limits":{"cpu":"200m","memory":"256Mi"}}}]}}}}'
```

### 5. Services Not Accessible

**Symptoms:**
- Cannot access the application via NodePort
- `minikube service` command fails

**Solutions:**
```bash
# Get service details
kubectl get svc -n todo-chatbot

# Get specific service URL
minikube service todo-chatbot-release-frontend-svc --namespace todo-chatbot --url

# Use port forwarding as alternative
kubectl port-forward svc/todo-chatbot-release-frontend-svc 3000:3000 -n todo-chatbot

# Check service configuration
kubectl describe svc todo-chatbot-release-frontend-svc -n todo-chatbot
```

### 6. Application Startup Failures

**Symptoms:**
- Pods crash immediately after starting
- `CrashLoopBackOff` status
- Application logs show startup errors

**Solutions:**
```bash
# Check pod logs
kubectl logs -n todo-chatbot -l app=backend
kubectl logs -n todo-chatbot -l app=frontend

# Check previous logs if container has restarted
kubectl logs -n todo-chatbot -l app=frontend --previous

# Describe pod for detailed status
kubectl describe pod -n todo-chatbot -l app=frontend
kubectl describe pod -n todo-chatbot -l app=backend
```

### 7. Database Connection Issues

**Symptoms:**
- Backend shows database connection errors
- Application fails to start due to DB issues

**Solutions:**
```bash
# Check database initialization
kubectl exec -n todo-chatbot -it deployment/todo-chatbot-release-backend -- ls -la
kubectl exec -n todo-chatbot -it deployment/todo-chatbot-release-backend -- ls -la /app

# Temporarily connect to the backend container
kubectl exec -n todo-chatbot -it deployment/todo-chatbot-release-backend -- /bin/sh

# Verify environment variables
kubectl exec -n todo-chatbot -it deployment/todo-chatbot-release-backend -- env | grep DATABASE
```

### 8. Helm Installation Issues

**Symptoms:**
- Helm install/update fails
- Chart validation errors
- Resource conflicts

**Solutions:**
```bash
# Check Helm status
helm status todo-chatbot-release -n todo-chatbot

# Uninstall and reinstall
helm uninstall todo-chatbot-release -n todo-chatbot
kubectl delete namespace todo-chatbot
helm install todo-chatbot-release helm/todo-chatbot/ --namespace todo-chatbot --create-namespace

# Dry-run to check for errors before installing
helm install todo-chatbot-release helm/todo-chatbot/ --dry-run --debug

# Check for validation issues
helm lint helm/todo-chatbot/
```

### 9. Resource Limitations

**Symptoms:**
- Pods get evicted
- OOMKilled status
- Performance issues

**Solutions:**
```bash
# Check resource usage
kubectl top pods -n todo-chatbot

# Update resource limits in values.yaml or via kubectl
kubectl patch deployment todo-chatbot-release-backend -n todo-chatbot -p '{"spec":{"template":{"spec":{"containers":[{"name":"backend","resources":{"requests":{"cpu":"300m","memory":"512Mi"},"limits":{"cpu":"600m","memory":"1Gi"}}}]}}}}'

# For frontend
kubectl patch deployment todo-chatbot-release-frontend -n todo-chatbot -p '{"spec":{"template":{"spec":{"containers":[{"name":"frontend","resources":{"requests":{"cpu":"200m","memory":"256Mi"},"limits":{"cpu":"400m","memory":"512Mi"}}}]}}}}'
```

## Frontend-Specific Issues

### Next.js Build Problems

**Issue**: Frontend fails to build due to missing dependencies or environment variables

**Solution**: Ensure the Dockerfile includes:
- Build dependencies for Alpine Linux (libc6-compat, python3, make, g++)
- All npm dependencies (including dev dependencies for build)
- Proper environment variables during build time

### Environment Variables

**Issue**: Frontend doesn't connect to backend service

**Solution**: Make sure the frontend deployment includes proper environment variables:
```yaml
env:
  - name: NEXT_PUBLIC_API_BASE_URL
    value: "http://todo-chatbot-release-backend-svc:8000"
```

## Diagnostic Commands

### General Diagnostics
```bash
# Check cluster status
kubectl cluster-info

# Check all namespaces
kubectl get namespaces

# Check all resources in todo-chatbot namespace
kubectl get all -n todo-chatbot

# Check events for issues
kubectl get events -n todo-chatbot --sort-by='.lastTimestamp'
```

### Network Diagnostics
```bash
# Check network policies (if any)
kubectl get networkpolicy -n todo-chatbot

# Check if services are properly configured
kubectl get endpoints -n todo-chatbot

# Test connectivity between services (from inside cluster)
kubectl run tmp-shell --rm -i --tty --image nicolaka/netshoot -- /bin/bash
# Inside the netshoot container:
# curl http://todo-chatbot-release-backend-svc:8000/health
```

### Storage Diagnostics
```bash
# Check persistent volumes (if using persistent storage)
kubectl get pv,pvc -n todo-chatbot

# Check storage classes
kubectl get storageclass
```

## Debugging Strategies

### 1. Progressive Troubleshooting
1. Check if Minikube is running: `minikube status`
2. Verify cluster accessibility: `kubectl cluster-info`
3. Check namespace exists: `kubectl get namespaces`
4. Examine deployments: `kubectl get deployments -n todo-chatbot`
5. Inspect pods: `kubectl get pods -n todo-chatbot`
6. Review logs: `kubectl logs -n todo-chatbot -l app=backend`
7. Describe problematic resources: `kubectl describe pod <pod-name> -n todo-chatbot`

### 2. Isolation Testing
Deploy individual components to isolate issues:
```bash
# Deploy only backend first
kubectl apply -f helm/todo-chatbot/templates/backend-deployment.yaml -n todo-chatbot

# Once backend is working, deploy frontend
kubectl apply -f helm/todo-chatbot/templates/frontend-deployment.yaml -n todo-chatbot
```

### 3. Log Analysis Patterns
Look for these common error patterns in logs:
- Database connection errors
- Missing environment variables
- Permission denied errors
- Resource exhaustion errors
- Dependency startup ordering issues
- Frontend build failures
- Next.js configuration errors

## Recovery Procedures

### Complete Reset
```bash
# Remove everything and start fresh
helm uninstall todo-chatbot-release -n todo-chatbot || true
kubectl delete namespace todo-chatbot || true
kubectl delete pvc --all -n todo-chatbot || true  # If using persistent storage
minikube delete
minikube start --cpus=2 --memory=4g --disk-size=10g
# Then restart the deployment process
```

### Partial Recovery
```bash
# Restart specific deployment
kubectl rollout restart deployment/todo-chatbot-release-backend -n todo-chatbot
kubectl rollout restart deployment/todo-chatbot-release-frontend -n todo-chatbot

# Force delete problematic pods to trigger recreation
kubectl delete pod -n todo-chatbot -l app=backend --grace-period=0 --force
kubectl delete pod -n todo-chatbot -l app=frontend --grace-period=0 --force

# Redeploy specific components
kubectl delete -f helm/todo-chatbot/templates/backend-deployment.yaml -n todo-chatbot
kubectl apply -f helm/todo-chatbot/templates/backend-deployment.yaml -n todo-chatbot
```

## Prevention Best Practices

1. Always build images before attempting deployment
2. Verify sufficient cluster resources before deployment
3. Use resource requests and limits appropriately
4. Implement health checks in deployments
5. Monitor resource usage during development
6. Test deployments in isolated environments first
7. Maintain backup configurations for rollback
8. Ensure frontend build dependencies are properly handled in Dockerfile
9. Set appropriate environment variables for both build and runtime