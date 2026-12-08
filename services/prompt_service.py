from prompts.assessment_framework import (
    ASSESSMENT_FRAMEWORK
)

from prompts.risk_analysis_prompt import (
    RISK_ANALYSIS_PROMPT
)


def build_assessment_prompt(
    title,
    description,
    system,
    environment,
    downtime,
    rollback,
    knowledge
):

    return f"""
{ASSESSMENT_FRAMEWORK}

Knowledge Base

{knowledge}

Assessment Request

{RISK_ANALYSIS_PROMPT.format(
    title=title,
    description=description,
    system=system,
    environment=environment,
    downtime=downtime,
    rollback=rollback
)}
"""