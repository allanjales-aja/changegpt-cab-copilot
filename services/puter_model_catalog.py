import random


PUTER_MODELS = (
    {
        "provider": "OpenAI",
        "name": "GPT-5.4 Nano",
        "id": "openai/gpt-5.4-nano"
    },
    {
        "provider": "Google",
        "name": "Gemini 3.5 Flash-Lite",
        "id": "google/gemini-3.5-flash-lite"
    },
    {
        "provider": "Qwen",
        "name": "Qwen4-35B-A3B",
        "id": "qwen/qwen4-35b-a3b"
    },
    {
        "provider": "MiniMax",
        "name": "MiniMax M3.1 Flash",
        "id": "minimax/minimax-m3.1-flash"
    },
    {
        "provider": "DeepSeek",
        "name": "DeepSeek V4.1 Flash 1017",
        "id": "deepseek/deepseek-v4.1-flash-1017"
    },
    {
        "provider": "Amazon",
        "name": "Ergo 1.0",
        "id": "amazon/ergo-1.0"
    },
    {
        "provider": "InclusionAI",
        "name": "Ling 3.2 Flash",
        "id": "inclusionai/ling-3.2-flash"
    },
    {
        "provider": "Upstage AI",
        "name": "Solar Mini 4.5",
        "id": "upstage/solar-mini-4-5"
    },
    {
        "provider": "Subquadratic",
        "name": "SubQ Savant 1.4",
        "id": "subq/savant-1.4"
    },
    {
        "provider": "Liquid AI",
        "name": "LFM3-1.7B",
        "id": "liquid/lfm-3-1.7b"
    },
    {
        "provider": "NVIDIA",
        "name": "Nemotron 3.5 Super VL",
        "id": "nvidia/nemotron-3.5-super-vl"
    },
    {
        "provider": "RadixArk",
        "name": "DaisyRose 27B",
        "id": "radixark/daisyrose-27b"
    },
    {
        "provider": "Prism ML",
        "name": "Ternary Bonsai 2 9B",
        "id": "prism-ml/ternary-bonsai-2-9b"
    },
    {
        "provider": "Elorian",
        "name": "Glimpse",
        "id": "elorian/glimpse"
    },
    {
        "provider": "Particle AI",
        "name": "Particle-1",
        "id": "particle-ai/particle-1"
    }
)

PUTER_MODEL_LABELS = {
    model["id"]: f'{model["provider"]}: {model["name"]}'
    for model in PUTER_MODELS
}

PUTER_MODEL_IDS = tuple(model["id"] for model in PUTER_MODELS)


def choose_random_puter_model():
    return random.choice(PUTER_MODEL_IDS)
