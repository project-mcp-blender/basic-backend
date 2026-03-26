# Basic Backend

A FastAPI-based backend service for the AI frontend application.

## Features

- **FastAPI Framework**: Modern, fast web framework for building APIs
- **CORS Support**: Configured for React frontend integration
- **Health Check**: GET `/health` endpoint for monitoring
- **Agent Invoke**: POST `/agent/invoke` endpoint for AI interactions

## API Endpoints

### GET /health
Returns server health status.

**Response:**
```json
{
  "status": "healthy"
}
```

### POST /agent/invoke
Invokes the AI agent with user messages.

**Headers:**
```
jwt_token: <token>  // Pass-through for future auth
```

**Request Body:**
```json
{
  "type": "user",
  "query": "your message",
  "user_id": "user-001",
  "chat_id": "chat-001",
  "msg_id": "msg-001"
}
```

**Response:**
```json
{
  "type": "user",
  "response": "agent reply text",
  "user_id": "user-001",
  "chat_id": "chat-001",
  "msg_id": "new-uuid"
}
```

## Setup

1. Create a virtual environment:
```bash
python -m venv venv
venv\Scripts\activate  # Windows
```

2. Install dependencies:
```bash
pip install fastapi uvicorn python-dotenv requests pydantic
```

3. Set up environment variables in `.env`:
```
GEMINI_API_KEY=your_api_key_here
```

4. Run the server:
```bash
uvicorn main:app --reload
```

## Environment Variables

- `GEMINI_API_KEY`: API key for Google Generative AI (for chat endpoint)

## Development

The backend includes:
- `/chat` endpoint for direct AI interactions
- `/models` endpoint for listing available AI models
- Modular router structure for easy extension