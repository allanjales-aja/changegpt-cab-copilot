from prompts.risk_analysis import (
    RISK_ANALYSIS_PROMPT
)
from services.gemini_service import (
    generate_content
)
from services.knowledge_service import (
    load_knowledge
)
from prompts.assessment_framework import (
    ASSESSMENT_FRAMEWORK
)
from services.retrieval_service import (
    retrieve_knowledge
)

def analyze_change(
    title,
    description,
    system,
    environment,
    downtime,
    rollback
):
    knowledge = retrieve_knowledge(
    title,
    description,
    system,
    environment,
    downtime,
    rollback
    )
    
    prompt = f"""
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
        
    print(prompt)

    return generate_content(prompt)