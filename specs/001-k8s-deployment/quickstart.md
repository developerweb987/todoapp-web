# Quick Start Guide: Local Kubernetes Deployment (Minikube + Helm + AI DevOps)

## Prerequisites

Before starting, ensure you have the following tools installed:

- **Docker Desktop** (with Docker Engine running)
- **Minikube** (latest version)
- **Helm** (v3.x)
- **kubectl**
- **AI DevOps Tools**:
  - Gordon (Docker AI Agent)
  - kubectl-ai
  - Kagent

## Setup Process

### Step 1: Start Minikube Cluster

```bash
# Start Minikube with sufficient resources
minikube start --cpus=4 --memory=8192 --disk-size=40g

# Verify cluster is running
kubectl cluster-info
```

### Step 2: Prepare Docker Images

```bash
# Navigate to the project root directory
cd D:\todo-app-new

# Create docker directory structure
mkdir -p docker/frontend docker/backend

# Use Gordon (Docker AI Agent) to generate Dockerfiles for backend
cd backend
gordon generate dockerfile --app-type fastapi --output ../docker/backend/Dockerfile

# Use Gordon (Docker AI Agent) to generate Dockerfiles for frontend
cd ../frontend
gordon generate dockerfile --app-type react --output ../docker/frontend/Dockerfile

# Build Docker images
docker build -f docker/backend/Dockerfile -t todo-backend:latest backend/
docker build -f docker/frontend/Dockerfile -t todo-frontend:latest frontend/
```

### Step 3: Create Helm Chart

```bash
# Create helm directory structure
mkdir -p helm/todo-chatbot/templates

# Initialize Helm chart
cat > helm/todo-chatbot/Chart.yaml << EOF
apiVersion: v2
name: todo-chatbot
description: Helm chart for Todo AI Chatbot
type: application
version: 0.1.0
appVersion: "1.0.0"
EOF

# Create values.yaml
cat > helm/todo-chatbot/values.yaml << EOF
# Default values for todo-chatbot
backend:
  image:
    repository: todo-backend
    tag: latest
    pullPolicy: IfNotPresent
  service:
    type: NodePort
    port: 8000
  replicas: 1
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
  replicas: 1
  resources:
    limits:
      cpu: 300m
      memory: 256Mi
    requests:
      cpu: 150m
      memory: 128Mi
EOF

# Create backend deployment template
cat > helm/todo-chatbot/templates/backend-deployment.yaml << 'EOF'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ include "todo-chatbot.fullname" . }}-backend
  labels:
    {{- include "todo-chatbot.labels" . | nindent 4 }}
spec:
  replicas: {{ .Values.backend.replicas }}
  selector:
    matchLabels:
      {{- include "todo-chatbot.selectorLabels" . | nindent 6 }}
      app: backend
  template:
    metadata:
      labels:
        {{- include "todo-chatbot.selectorLabels" . | nindent 8 }}
        app: backend
    spec:
      containers:
        - name: backend
          image: "{{ .Values.backend.image.repository }}:{{ .Values.backend.image.tag }}"
          imagePullPolicy: {{ .Values.backend.image.pullPolicy }}
          ports:
            - containerPort: 8000
          resources:
            {{- toYaml .Values.backend.resources | nindent 12 }}
---
apiVersion: v1
kind: Service
metadata:
  name: {{ include "todo-chatbot.fullname" . }}-backend-svc
  labels:
    {{- include "todo-chatbot.labels" . | nindent 4 }}
spec:
  type: {{ .Values.backend.service.type }}
  ports:
    - port: {{ .Values.backend.service.port }}
      targetPort: 8000
      protocol: TCP
      name: http
  selector:
    {{- include "todo-chatbot.selectorLabels" . | nindent 4 }}
    app: backend
EOF

# Create frontend deployment template
cat > helm/todo-chatbot/templates/frontend-deployment.yaml << 'EOF'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ include "todo-chatbot.fullname" . }}-frontend
  labels:
    {{- include "todo-chatbot.labels" . | nindent 4 }}
spec:
  replicas: {{ .Values.frontend.replicas }}
  selector:
    matchLabels:
      {{- include "todo-chatbot.selectorLabels" . | nindent 6 }}
      app: frontend
  template:
    metadata:
      labels:
        {{- include "todo-chatbot.selectorLabels" . | nindent 8 }}
        app: frontend
    spec:
      containers:
        - name: frontend
          image: "{{ .Values.frontend.image.repository }}:{{ .Values.frontend.image.tag }}"
          imagePullPolicy: {{ .Values.frontend.image.pullPolicy }}
          ports:
            - containerPort: 3000
          resources:
            {{- toYaml .Values.frontend.resources | nindent 12 }}
---
apiVersion: v1
kind: Service
metadata:
  name: {{ include "todo-chatbot.fullname" . }}-frontend-svc
  labels:
    {{- include "todo-chatbot.labels" . | nindent 4 }}
spec:
  type: {{ .Values.frontend.service.type }}
  ports:
    - port: {{ .Values.frontend.service.port }}
      targetPort: 3000
      protocol: TCP
      name: http
  selector:
    {{- include "todo-chatbot.selectorLabels" . | nindent 4 }}
    app: frontend
EOF

# Create helper templates
cat > helm/todo-chatbot/templates/_helpers.tpl << 'EOF'
{{/*
Expand the name of the chart.
*/}}
{{- define "todo-chatbot.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/*
Create a default fully qualified app name.
*/}}
{{- define "todo-chatbot.fullname" -}}
{{- if .Values.fullnameOverride }}
{{- .Values.fullnameOverride | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- $name := default .Chart.Name .Values.nameOverride }}
{{- if contains $name .Release.Name }}
{{- .Release.Name | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- printf "%s-%s" .Release.Name $name | trunc 63 | trimSuffix "-" }}
{{- end }}
{{- end }}
{{- end }}

{{/*
Create chart name and version as used by the chart label.
*/}}
{{- define "todo-chatbot.chart" -}}
{{- printf "%s-%s" .Chart.Name .Chart.Version | replace "+" "_" | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/*
Common labels
*/}}
{{- define "todo-chatbot.labels" -}}
helm.sh/chart: {{ include "todo-chatbot.chart" . }}
{{ include "todo-chatbot.selectorLabels" . }}
{{- if .Chart.AppVersion }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
{{- end }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end }}

{{/*
Selector labels
*/}}
{{- define "todo-chatbot.selectorLabels" -}}
app.kubernetes.io/name: {{ include "todo-chatbot.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end }}
EOF
```

### Step 4: Install the Helm Chart

```bash
# Add the current directory to Helm's repository cache
# Install the chart
helm install todo-chatbot-release helm/todo-chatbot/

# Verify installation
kubectl get pods
kubectl get services
```

## AI-Assisted Operations

### Using kubectl-ai for Common Tasks

```bash
# Scale the backend to 3 replicas
kubectl ai "scale deployment todo-chatbot-release-backend --replicas=3"

# Check the status of deployments
kubectl ai "show deployment status"

# Get detailed information about the backend service
kubectl ai "describe service todo-chatbot-release-backend-svc"

# Troubleshoot pod issues
kubectl ai "diagnose why pods are not ready"
```

### Using Kagent for Cluster Health

```bash
# Check cluster health
kubectl kagent health

# Get resource optimization suggestions
kubectl kagent suggest

# Analyze cluster performance
kubectl kagent analyze
```

## Access the Application

```bash
# Get the frontend URL
minikube service todo-chatbot-release-frontend-svc --url

# Get the backend URL
minikube service todo-chatbot-release-backend-svc --url
```

## Development Workflow

### Making Changes

1. Update your application code in the respective directories (backend/ or frontend/)
2. Rebuild the Docker image:
   ```bash
   docker build -f docker/backend/Dockerfile -t todo-backend:latest backend/
   ```
3. Update the Helm release:
   ```bash
   helm upgrade todo-chatbot-release helm/todo-chatbot/ --set backend.image.tag=latest
   ```

### Cleanup

```bash
# Uninstall the Helm release
helm uninstall todo-chatbot-release

# Stop Minikube
minikube stop

# Delete the Minikube cluster
minikube delete
```

## Troubleshooting

### Common Issues

1. **Images not found**: Ensure Docker images are built and tagged correctly
2. **Services not accessible**: Check if Minikube is running and services are exposed correctly
3. **Resource constraints**: Increase Minikube resources if pods are stuck in pending state

### Helpful Commands

```bash
# Check Minikube status
minikube status

# View pod logs
kubectl logs -l app=backend
kubectl logs -l app=frontend

# Get detailed pod information
kubectl describe pods -l app=backend

# Check Helm release status
helm status todo-chatbot-release
```