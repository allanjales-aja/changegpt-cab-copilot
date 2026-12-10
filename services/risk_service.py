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
from services.semantic_retrieval_service import (
    semantic_retrieve
)
from services.providers.provider_factory import (
    get_provider
)
from services.prompt_service import (
    build_assessment_prompt
)

def analyze_change(
    title,
    description,
    system,
    environment,
    downtime,
    rollback,
    provider_name=None,
    model_name=None
):
    prompt, knowledge = prepare_change_analysis(
        title,
        description,
        system,
        environment,
        downtime,
        rollback
    )

    provider = get_provider(
        provider_name
    )

    return provider.generate(
        prompt,
        model_name
    )


def prepare_change_analysis(
    title,
    description,
    system,
    environment,
    downtime,
    rollback
):
    query = f"""
    Title:
    {title}
    
    Description:
    {description}
    
    System:
    {system}
    
    Environment:
    {environment}
    
    Downtime:
    {downtime}
    
    Rollback:
    {rollback}
    """

    results = semantic_retrieve(
        query,
        top_k=3
    )
    
    retrieved_documents = [
    result["document"]
    for _, result in results
    ]
    
    print(
    f"\nRetrieved Documents: {retrieved_documents}"
    )
    
    knowledge = "\n\n".join(
        [
            result["chunk"]
            for _, result in results
        ]
    )
    
    prompt = build_assessment_prompt(
        title=title,
        description=description,
        system=system,
        environment=environment,
        downtime=downtime,
        rollback=rollback,
        knowledge=knowledge
    )

    return prompt, knowledge