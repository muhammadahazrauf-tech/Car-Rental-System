"""Reads every setting from backend/.env so no secret lives in the code."""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret")
JWT_HOURS = int(os.getenv("JWT_EXPIRES_HOURS", "24"))
ORIGINS = [o.strip() for o in os.getenv("CLIENT_ORIGIN", "http://localhost:5173").split(",")]
PORT = int(os.getenv("PORT", "5000"))
DEBUG = os.getenv("FLASK_DEBUG", "1") == "1"

ADMIN_NAME = os.getenv("ADMIN_NAME", "Admin")
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@carrental.com").lower()
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")

# Gemini (AI assistant). The key stays on the server and is never sent to the browser.
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODELS = [m.strip() for m in os.getenv("GEMINI_MODELS", "gemini-3.5-flash-lite,gemini-3.8-flash").split(",") if m.strip()]
