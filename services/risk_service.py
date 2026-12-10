from services.semantic_retrieval_service import (
    semantic_retrieve
)
from services.prompt_service import (
    build_assessment_prompt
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