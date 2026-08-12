"""Email configuration for local development and Render."""
import os
from dotenv import load_dotenv

load_dotenv()
EMAIL = os.getenv("EMAIL", "").strip()
APP_PASSWORD = os.getenv("APP_PASSWORD", "").strip()
