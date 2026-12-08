from services.semantic_retrieval_service import (
    semantic_retrieve
)

query = (
    "change impacting customers in production"
)

results = (
    semantic_retrieve(
        query
    )
)

for score, result in results:

    print(
        f"Score: {score:.4f}"
    )

    print(
        result["document"]
    )

    print(
        result["chunk"]
    )

    print(
        "-" * 50
    )