from prompts.risk_analysis import (
    RISK_ANALYSIS_PROMPT
)

from services.gemini_service import (
    generate_content
)


def analyze_change(
    title,
    description,
    system,
    rollback
):
    prompt = RISK_ANALYSIS_PROMPT.format(
        title=title,
        description=description,
        system=system,
        rollback=rollback
    )
    
    print(prompt)

    return generate_content(prompt)