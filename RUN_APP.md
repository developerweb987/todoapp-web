# Running the AI-Powered Todo Chatbot

## Prerequisites
- Python 3.11+
- Node.js 18+ (for frontend development)
- All dependencies from requirements.txt installed
- OpenAI API key

## Setup Instructions

1. **Install backend dependencies:**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Initialize the database:**
   ```bash
   python init_db.py
   ```

3. **Configure environment variables:**
   Create a `.env` file in the backend directory with:
   ```bash
   # Database configuration
   DATABASE_URL="postgresql://username:password@localhost/todo_chatbot"

   # OpenAI configuration
   OPENAI_API_KEY=your_openai_api_key_here

   # Better Auth configuration
   BETTER_AUTH_SECRET=your_better_auth_secret_here
   ```

4. **Run the backend application:**
   ```bash
   # Navigate to the backend directory
   cd backend

   # Start the FastAPI server
   python -m uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
   ```

5. **[Optional] Run the frontend:**
   ```bash
   # In a new terminal, navigate to the frontend directory
   cd frontend

   # Install dependencies
   npm install

   # Start the development server
   npm run dev
   ```

## Alternative Method
If the above doesn't work, try:
```bash
cd backend
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

## Access the Application
Once the server is running, you can access:
- API Documentation: http://localhost:8000/docs
- Health Check: http://localhost:8000/health
- API Root: http://localhost:8000/
- Chat API: http://localhost:8000/api/v1/chat/

## API Endpoints

### Chat API
- `POST /api/v1/chat/` - Send a message to the AI assistant
- `GET /api/v1/chat/{conversation_id}` - Get a specific conversation
- `GET /api/v1/chat/user/{user_id}` - Get all conversations for a user

## Environment Variables
The application uses environment variables defined in `backend/.env` for configuration.

## Troubleshooting
- If you get a "command not found" error for uvicorn, ensure it's installed: `pip install uvicorn`
- Make sure you're in the backend directory when running the uvicorn command
- Port 8000 must be available
- Verify your OpenAI API key is correctly set in the environment variables
- If database connection fails, check your DATABASE_URL configuration