# Troubleshooting Guide: AI-Powered Todo Chatbot

## Common Issues and Solutions

### 1. "An error occurred while making the request"
**Cause:** Frontend cannot connect to the backend API
**Solutions:**
- Ensure the backend server is running on port 8000
- Check that NEXT_PUBLIC_API_BASE_URL is set correctly in frontend/.env.local
- Verify the backend server process is active (check with `netstat -ano | findstr :8000`)
- Make sure firewall isn't blocking the connection

### 2. Port Binding Errors (Address already in use)
**Cause:** Another process is using the required port
**Solutions:**
- Find the process: `netstat -ano | findstr :8000`
- Kill the process: `taskkill /PID <PID> /F`
- Or use a different port for either frontend or backend

### 3. Database Connection Issues
**Cause:** Backend cannot connect to the database
**Solutions:**
- Check database connection string in backend configuration
- Ensure PostgreSQL/SQLite is running and accessible
- Verify database credentials

### 4. OpenAI API Connection Errors
**Cause:** Issues connecting to the OpenAI API for chat functionality
**Solutions:**
- Verify your OPENAI_API_KEY is set correctly in backend/.env
- Check that your OpenAI account has sufficient credits
- Ensure your network allows connections to OpenAI's API endpoints
- Confirm the API key hasn't expired or been revoked

### 5. MCP Tool Execution Failures
**Cause:** Issues with AI agent calling MCP tools for todo operations
**Solutions:**
- Check that all MCP tool files exist in `backend/src/services/mcp_tools/`
- Verify the function definitions match the schema in `agent_service.py`
- Review the error logs for specific function execution issues
- Ensure database permissions allow CRUD operations

### 6. Environment Variable Issues
**Cause:** Missing or incorrect environment variables
**Solutions:**
- Ensure NEXT_PUBLIC_API_BASE_URL is set in frontend/.env.local
- Verify OPENAI_API_KEY is set in backend/.env
- Verify DATABASE_URL is set in backend/.env
- Verify all required environment variables are present
- Restart the frontend after changing environment variables

### 7. Token/Authentication Issues
**Cause:** Invalid or expired JWT tokens
**Solutions:**
- Clear browser storage/localStorage
- Log out and log back in
- Check that the backend authentication endpoints are working

### 8. Frontend-Backend Communication Problems
**Cause:** Issues between frontend and backend API communication
**Solutions:**
- Verify the backend server is running on the expected port
- Check that the frontend is configured with the correct backend URL
- Review CORS settings in `main.py` if running on different domains/ports
- Ensure API endpoints match the expected format

## Quick Checks

1. Is the backend running? Test: `curl http://localhost:8000/health`
2. Is the OpenAI API key configured? Test: `echo $OPENAI_API_KEY` (Linux/Mac) or `echo %OPENAI_API_KEY%` (Windows)
3. Are environment variables set correctly?
4. Is the database accessible?
5. Are there any CORS issues?
6. Can the AI agent reach the OpenAI API?

## Restarting Services

To restart everything cleanly:
1. Kill any existing server processes
2. Run `start_both_servers.bat`
3. Check the console output for any errors
4. Verify the chat functionality is working by sending a test message

## Specific Error Diagnostics

### For Chat API Issues:
- Check: `curl -X POST http://localhost:8000/api/v1/chat/ -H "Content-Type: application/json" -d '{"message":"test"}'`
- Verify: The response contains a proper AI-generated response

### For Database Issues:
- Check: `curl http://localhost:8000/health`
- Verify: The health check passes and database connectivity is confirmed