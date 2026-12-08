from services.embedding_service import (
    generate_embedding
)

text = """
Production changes must include
a tested rollback plan.
"""

embedding = generate_embedding(
    text
)

print(
    f"Embedding size: {len(embedding)}"
)

print(
    f"Embedding type: {type(embedding)}"
)

print(
    f"Value type: {type(embedding[0])}"
)

print(
    "First 10 values:"
)

print(
    embedding[:10]
)