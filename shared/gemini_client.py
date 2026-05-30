from google import genai
from shared.config import GEMINI_API_KEY

client = genai.Client(
    api_key=GEMINI_API_KEY
)
