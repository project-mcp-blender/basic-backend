# backend/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from endpoint import router

app = FastAPI()

# Enable CORS for React frontend (Vite/localhost)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router)
