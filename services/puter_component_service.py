from pathlib import Path

import streamlit.components.v1 as components


_puter_component = components.declare_component(
    "changegpt_puter_ai",
    path=str(Path(__file__).with_name("puter_component"))
)


def render_puter_component(
    prompt: str,
    model: str,
    request_id: str,
    action: str = "chat"
):
    if action != "auth":
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("Puter requests require a non-empty text prompt.")
        if not isinstance(model, str) or not model.strip():
            raise ValueError("Puter requests require a model ID.")

    return _puter_component(
        action=action,
        prompt=prompt,
        model=model,
        request_id=request_id,
        default=None,
        key=request_id
    )
