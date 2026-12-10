from dotenv import load_dotenv
import os

load_dotenv()

#print(os.getenv("GOOGLE_API_KEY"))
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

CURRENT_PROVIDER = "puter"