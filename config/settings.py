from dotenv import load_dotenv
import os

load_dotenv()

#print(os.getenv("GOOGLE_API_KEY"))
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

MODEL_NAME = "gemini-3.5-flash-lite"

PUTER_MODEL = os.getenv(
    "PUTER_MODEL",
    "gpt-5.4-nano"
)

MODEL_PROVIDER = (
    os.getenv(
        "MODEL_PROVIDER",
        "gemini"
    )
)

if MODEL_PROVIDER == "puter":
    MODEL_NAME = PUTER_MODEL

CURRENT_PROVIDER = MODEL_PROVIDER

SUPPORTED_PROVIDERS = [
    "gemini",
    "puter"
]