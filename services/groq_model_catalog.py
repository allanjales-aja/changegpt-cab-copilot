import random


GROQ_MODELS = (
    {
        "name": "Qwen 3.8 27B (Preview)",
        "id": "qwen/qwen3.8-27b"
    },
)

GROQ_MODEL_LABELS = {
    model["id"]: model["name"]
    for model in GROQ_MODELS
}

GROQ_MODEL_IDS = tuple(model["id"] for model in GROQ_MODELS)


def choose_random_groq_model():
    return random.choice(GROQ_MODEL_IDS)
