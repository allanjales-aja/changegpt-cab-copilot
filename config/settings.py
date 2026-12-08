from dotenv import load_dotenv
import os

load_dotenv()

#print(os.getenv("GOOGLE_API_KEY"))
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

MODEL_NAME = "gemini-3.5-flash-lite"

CURRENT_PROVIDER = "gemini"

SUPPORTED_PROVIDERS = [
    "gemini"
]

MODEL_PROVIDER = (
    os.getenv(
        "MODEL_PROVIDER",
        "gemini"
    )
)