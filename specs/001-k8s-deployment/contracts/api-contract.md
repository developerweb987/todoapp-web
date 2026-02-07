# API Contract: Todo AI Chatbot

## Backend API Contract (FastAPI)

### Base URL
- Production: `http://todo-backend-service:8000`
- Local: `http://localhost:8000` or obtained via `minikube service`

### Endpoints

#### 1. Health Check
- **Endpoint**: `GET /health`
- **Description**: Check the health status of the backend service
- **Response**:
  ```json
  {
    "status": "healthy",
    "timestamp": "2026-02-05T12:30:00Z",
    "version": "1.0.0"
  }
  ```

#### 2. Get All Todos
- **Endpoint**: `GET /todos`
- **Description**: Retrieve all todos from the database
- **Response**:
  ```json
  {
    "todos": [
      {
        "id": 1,
        "title": "Sample Todo",
        "description": "Sample Description",
        "completed": false,
        "created_at": "2026-02-05T12:30:00Z"
      }
    ]
  }
  ```

#### 3. Create Todo
- **Endpoint**: `POST /todos`
- **Request Body**:
  ```json
  {
    "title": "New Todo",
    "description": "Todo Description",
    "completed": false
  }
  ```
- **Response**:
  ```json
  {
    "id": 2,
    "title": "New Todo",
    "description": "Todo Description",
    "completed": false,
    "created_at": "2026-02-05T12:31:00Z"
  }
  ```

#### 4. Get Todo by ID
- **Endpoint**: `GET /todos/{id}`
- **Path Parameter**: `id` (integer)
- **Response**:
  ```json
  {
    "id": 1,
    "title": "Sample Todo",
    "description": "Sample Description",
    "completed": false,
    "created_at": "2026-02-05T12:30:00Z"
  }
  ```

#### 5. Update Todo
- **Endpoint**: `PUT /todos/{id}`
- **Path Parameter**: `id` (integer)
- **Request Body**:
  ```json
  {
    "title": "Updated Todo",
    "description": "Updated Description",
    "completed": true
  }
  ```
- **Response**:
  ```json
  {
    "id": 1,
    "title": "Updated Todo",
    "description": "Updated Description",
    "completed": true,
    "created_at": "2026-02-05T12:30:00Z",
    "updated_at": "2026-02-05T12:35:00Z"
  }
  ```

#### 6. Delete Todo
- **Endpoint**: `DELETE /todos/{id}`
- **Path Parameter**: `id` (integer)
- **Response**: 204 No Content

#### 7. AI Chat Interface
- **Endpoint**: `POST /chat`
- **Description**: Send a message to the AI chatbot for processing
- **Request Body**:
  ```json
  {
    "message": "Add a new todo item called 'Buy groceries'",
    "user_id": "user-123"
  }
  ```
- **Response**:
  ```json
  {
    "response": "I've added 'Buy groceries' to your todo list.",
    "action": "create_todo",
    "todo_id": 3,
    "timestamp": "2026-02-05T12:40:00Z"
  }
  ```

## Frontend API Contract (UI Components)

### Component: TodoList
- **Props**:
  - `todos`: Array of todo objects
  - `onComplete`: Function to call when a todo is completed
  - `onDelete`: Function to call when a todo is deleted
- **Events**: None
- **Methods**: None

### Component: TodoForm
- **Props**: None
- **Events**:
  - `onSubmit`: Triggered when a new todo is submitted
- **Methods**: None

### Component: ChatInterface
- **Props**:
  - `onSendMessage`: Function to call when sending a message to the backend
- **Events**:
  - `onMessageReceived`: Triggered when a response is received from the backend
- **Methods**: None

## Service Contracts

### Database Service Contract
- **Interface**: `DatabaseService`
- **Methods**:
  - `getAllTodos()`: Returns array of todos
  - `createTodo(todo)`: Creates a new todo, returns created todo
  - `getTodoById(id)`: Returns a single todo by ID
  - `updateTodo(id, updates)`: Updates a todo, returns updated todo
  - `deleteTodo(id)`: Deletes a todo, returns void

### AI Service Contract
- **Interface**: `AIService`
- **Methods**:
  - `processChatMessage(message, userId)`: Processes a chat message, returns AI response object

### HTTP Client Contract
- **Interface**: `HttpClient`
- **Methods**:
  - `get(url, options)`: Performs GET request
  - `post(url, data, options)`: Performs POST request
  - `put(url, data, options)`: Performs PUT request
  - `del(url, options)`: Performs DELETE request