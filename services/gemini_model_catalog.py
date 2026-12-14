import random


GEMINI_MODELS = (
    {
        "name": "Gemini 3.5 Flash Lite",
        "id": "gemini-3.5-flash-lite"
    },
    {
        "name": "Gemini 3.1 Flash Lite",
        "id": "gemini-3.1-flash-lite"
    }
)

GEMINI_MODEL_LABELS = {
    model["id"]: model["name"]
    for model in GEMINI_MODELS
}

GEMINI_MODEL_IDS = tuple(model["id"] for model in GEMINI_MODELS)


def choose_random_gemini_model():
    return random.choice(GEMINI_MODEL_IDS)
