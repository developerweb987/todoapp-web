# Quickstart Guide: AI-Powered Todo Chatbot

## Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL-compatible database (Neon recommended)
- OpenAI API key
- MCP SDK compatible environment

## Setup

### Backend Setup

1. Install Python dependencies:
```bash
pip install fastapi sqlmodel psycopg[binary] openai python-multipart
```

2. Set environment variables:
```bash
export DATABASE_URL="postgresql://username:password@localhost/dbname"
export OPENAI_API_KEY="your-openai-key"
export BETTER_AUTH_SECRET="your-auth-secret"
```

3. Run database migrations:
```bash
# This would be implemented as part of the setup
python -m backend.migrate
```

### Frontend Setup

1. Install Node.js dependencies:
```bash
npm install @openai/chatkit
```

2. Configure API endpoints in frontend:
```typescript
// api configuration
const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000';
```

## Running the Application

### Development

1. Start backend:
```bash
cd backend && uvicorn src.main:app --reload
```

2. Start frontend:
```bash
cd frontend && npm start
```

### Production

1. Build frontend:
```bash
cd frontend && npm run build
```

2. Deploy with backend:
```bash
# Production deployment command would be implemented
gunicorn src.main:app
```

## API Endpoints

### Chat Endpoint
- Method: POST
- Path: `/api/{user_id}/chat`
- Headers: Authorization with valid token
- Body: `{ "conversation_id": "optional", "message": "user message" }`
- Response: `{ "conversation_id": "string", "response": "ai response", "tool_calls": [] }`

## Authentication

The system uses Better Auth for user authentication. Users must be authenticated before accessing chat functionality.

## MCP Tools

The system implements these MCP tools:
- `add_task`: Create new todo items
- `list_tasks`: Retrieve user's todo items
- `complete_task`: Mark tasks as completed
- `delete_task`: Remove tasks from list
- `update_task`: Modify existing tasks