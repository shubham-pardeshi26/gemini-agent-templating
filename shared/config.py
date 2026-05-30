import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GOOGLE_SEARCH_OFFLINE = os.getenv("GOOGLE_SEARCH_OFFLINE", "0") == "1"
