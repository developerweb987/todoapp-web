# Data Model: Local Kubernetes Deployment (Minikube + Helm + AI DevOps)

## Phase 1: Entity Relationships and Data Structures

### 1. Application Configuration Entities

#### Backend Application Configuration
- **Entity**: BackendAppConfig
- **Fields**:
  - name: String (application name, e.g., "todo-backend")
  - image: String (Docker image reference with tag)
  - replicas: Integer (desired number of pod replicas)
  - port: Integer (port number for service exposure)
  - envVars: Map[String, String] (environment variables)
  - resources: Object (CPU/memory limits and requests)
  - healthChecks: Object (liveness and readiness probe configuration)

#### Frontend Application Configuration
- **Entity**: FrontendAppConfig
- **Fields**:
  - name: String (application name, e.g., "todo-frontend")
  - image: String (Docker image reference with tag)
  - replicas: Integer (desired number of pod replicas)
  - port: Integer (port number for service exposure)
  - envVars: Map[String, String] (environment variables)
  - resources: Object (CPU/memory limits and requests)
  - healthChecks: Object (liveness and readiness probe configuration)

### 2. Deployment Infrastructure Entities

#### Kubernetes Namespace
- **Entity**: K8sNamespace
- **Fields**:
  - name: String (namespace identifier)
  - labels: Map[String, String] (organizational labels)
  - annotations: Map[String, String] (configuration annotations)

#### Helm Chart Configuration
- **Entity**: HelmChartConfig
- **Fields**:
  - name: String (chart name)
  - version: String (semantic version)
  - description: String (purpose of the chart)
  - appVersion: String (application version)
  - values: Object (default configuration values)
  - dependencies: Array[HelmDependency] (chart dependencies)

#### Helm Dependency
- **Entity**: HelmDependency
- **Fields**:
  - name: String (dependency name)
  - version: String (required version)
  - repository: String (chart repository URL)
  - condition: String (condition for enabling dependency)

### 3. Container Image Entities

#### Docker Image
- **Entity**: DockerImage
- **Fields**:
  - name: String (image name)
  - tag: String (version tag)
  - registry: String (registry URL, if not default)
  - buildContext: String (path to build context)
  - dockerfilePath: String (path to Dockerfile)
  - buildArgs: Map[String, String] (build-time variables)

### 4. Service Discovery and Networking

#### Kubernetes Service
- **Entity**: K8sService
- **Fields**:
  - name: String (service name)
  - namespace: String (target namespace)
  - type: String ("ClusterIP", "NodePort", "LoadBalancer", or "ExternalName")
  - selector: Map[String, String] (pod selector labels)
  - ports: Array[ServicePort] (port mappings)
  - annotations: Map[String, String] (service annotations)

#### Service Port
- **Entity**: ServicePort
- **Fields**:
  - name: String (port name)
  - port: Integer (service port)
  - targetPort: Integer or String (target port in pod)
  - protocol: String ("TCP", "UDP", or "SCTP")

### 5. Deployment and Scaling

#### Kubernetes Deployment
- **Entity**: K8sDeployment
- **Fields**:
  - name: String (deployment name)
  - namespace: String (target namespace)
  - replicas: Integer (desired replica count)
  - selector: Object (label selector for pods)
  - template: PodTemplate (pod template specification)
  - strategy: DeploymentStrategy (update strategy)

#### Pod Template
- **Entity**: PodTemplate
- **Fields**:
  - labels: Map[String, String] (pod labels)
  - spec: PodSpec (pod specification)

#### Pod Spec
- **Entity**: PodSpec
- **Fields**:
  - containers: Array[Container] (container definitions)
  - volumes: Array[Volume] (volume specifications)
  - nodeSelector: Map[String, String] (node selection constraints)
  - tolerations: Array[Toleration] (taint tolerations)

#### Container
- **Entity**: Container
- **Fields**:
  - name: String (container name)
  - image: String (image reference)
  - ports: Array[ContainerPort] (exposed ports)
  - env: Array[EnvVar] (environment variables)
  - resources: ResourceRequirements (resource limits and requests)
  - livenessProbe: Probe (liveness check)
  - readinessProbe: Probe (readiness check)

#### Environment Variable
- **Entity**: EnvVar
- **Fields**:
  - name: String (variable name)
  - value: String (variable value) or ValueFromSource (value source)

### 6. Infrastructure Validation

#### Deployment Validation
- **Entity**: DeploymentValidation
- **Fields**:
  - deploymentName: String (target deployment)
  - namespace: String (target namespace)
  - expectedReplicas: Integer (expected replica count)
  - readyReplicas: Integer (ready replica count)
  - validationTimeout: Integer (timeout in seconds)
  - successCriteria: String (criteria for successful validation)

#### Resource Validation
- **Entity**: ResourceValidation
- **Fields**:
  - resourceName: String (name of resource to validate)
  - resourceType: String (type of resource: "deployment", "service", etc.)
  - namespace: String (namespace containing resource)
  - validationRules: Array[ValidationRule] (validation criteria)

#### Validation Rule
- **Entity**: ValidationRule
- **Fields**:
  - ruleType: String ("exists", "status", "config", etc.)
  - expectedValue: Any (expected value)
  - validationPath: String (JSON path to validate)
  - errorMessage: String (message if validation fails)