from services.embedding_service import (
    generate_embedding
)

from services.vector_store_service import (
    load_vector_store
)

from services.similarity_service import (
    cosine_similarity
)

def semantic_retrieve(
    query,
    top_k=3
):

    query_embedding = (
        generate_embedding(
            query
        )
    )

    vector_store = (
        load_vector_store()
    )

    scored_chunks = []

    for record in vector_store:

        similarity = (
            cosine_similarity(
                query_embedding,
                record["embedding"]
            )
        )

        scored_chunks.append(
            (
                similarity,
                record
            )
        )

    scored_chunks.sort(
        reverse=True,
        key=lambda item:
        item[0]
    )

    return scored_chunks[:top_k]