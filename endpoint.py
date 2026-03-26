# backend/endpoint.py
import os
import requests
from fastapi import APIRouter, Header
from pydantic import BaseModel
from dotenv import load_dotenv


# 🔥 Force load .env file manually (bypasses VS Code env issues)
load_dotenv()

load_dotenv()

router = APIRouter()

class ChatRequest(BaseModel):
    message: str

# Load Gemini API key from .env
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

@router.post("/chat")
async def chat_endpoint(data: ChatRequest):
    user_message = data.message

    try:
        # ✅ Use a supported public model (text-bison) on the v1 API.
        #    If v1 is not available (404), we fall back to v1beta2.
        base_url_v1 = "https://generativelanguage.googleapis.com/v1"
        base_url_v1beta2 = "https://generativelanguage.googleapis.com/v1beta2"

        payload = {
            "prompt": {
                "text": f"You are a Blender AI assistant. Help with 3D modeling commands.\nUser: {user_message}"
            },
            "temperature": 0.4,
            "maxOutputTokens": 512,
        }

        def call_api(endpoint_url):
            return requests.post(endpoint_url, json=payload, timeout=30)

        # Try v1 first (stable).
        url_v1 = f"{base_url_v1}/models/text-bison-001:generateText?key={GEMINI_API_KEY}"
        response = call_api(url_v1)

        # If v1 isn't available (404), try v1beta2.
        if response.status_code == 404:
            url_v1beta2 = f"{base_url_v1beta2}/models/text-bison-001:generateText?key={GEMINI_API_KEY}"
            response = call_api(url_v1beta2)

        response_text = response.text.strip()
        try:
            result = response.json()
        except ValueError:
            print("GENERATIVE LANGUAGE RAW RESPONSE:", response.status_code, response_text)
            return {"response": f"Backend Error: Unexpected response (status {response.status_code}).\n{response_text}"}

        # 🔍 Debug (check terminal to see real response)
        print("GENERATIVE LANGUAGE RESPONSE:", result)

        # Parse the most common response shapes
        if "candidates" in result and len(result["candidates"]) > 0:
            first = result["candidates"][0]
            ai_text = first.get("output") or first.get("content") or str(first)
        else:
            # If API returns an error, show it instead of crashing
            ai_text = str(result)

        return {"response": ai_text}

    except Exception as e:
        return {"response": f"Backend Error: {str(e)}"}


@router.get("/models")
async def list_models():
    """List available Generative Language models for the configured API key."""

    url_v1 = f"https://generativelanguage.googleapis.com/v1/models?key={GEMINI_API_KEY}"
    url_v1beta2 = f"https://generativelanguage.googleapis.com/v1beta2/models?key={GEMINI_API_KEY}"

    # Try stable v1 first, fall back to v1beta2
    response = requests.get(url_v1, timeout=20)
    if response.status_code == 404:
        response = requests.get(url_v1beta2, timeout=20)

    try:
        return response.json()
    except ValueError:
        return {
            "error": "Invalid JSON response",
            "status_code": response.status_code,
            "body": response.text,
        }


@router.get("/health")
async def health_check():
    """Health check endpoint - public, no auth required."""
    return {"status": "healthy"}


class InvokeRequest(BaseModel):
    type: str  # "user" | "ai"
    query: str
    user_id: str
    chat_id: str
    msg_id: str  # ID of the user's message


class InvokeResponse(BaseModel):
    type: str
    response: str
    user_id: str
    chat_id: str
    msg_id: str  # new UUID for AI reply


@router.post("/agent/invoke")
async def agent_invoke(data: InvokeRequest, jwt_token: str = Header(None)):
    """
    Invoke agent endpoint.
    Header: jwt_token (pass-through, no auth enforced yet)
    """
    import uuid

    # For now, just echo back or generate a simple response
    # In real implementation, this would call the agent/graph logic
    ai_response = f"Agent response to: {data.query}"

    # Generate new UUID for AI message
    new_msg_id = str(uuid.uuid4())

    return InvokeResponse(
        type="user",  # As per spec, though this might be a typo and should be "ai"
        response=ai_response,
        user_id=data.user_id,
        chat_id=data.chat_id,
        msg_id=new_msg_id
    )

