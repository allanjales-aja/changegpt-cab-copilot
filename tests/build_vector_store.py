import os

from services.embedding_service import (
    generate_embedding
)

from services.chunking_service import (
    chunk_text
)

from services.vector_store_service import (
    save_vector_store
)


KNOWLEDGE_DIR = (
    "knowledge_base"
)


records = []


for root, _, files in os.walk(
    KNOWLEDGE_DIR
):

    for file_name in files:

        print(f"Processing: {file_name}")
        
        if not file_name.endswith(
            ".md"
        ):
            continue

        file_path = os.path.join(
            root,
            file_name
        )

        with open(
            file_path,
            "r",
            encoding="utf-8"
        ) as file:

            content = file.read()

        chunks = chunk_text(
            content
        )

        for chunk in chunks:

            embedding = (
                generate_embedding(
                    chunk
                )
            )

            records.append(
                {
                    "document":
                        file_name,

                    "chunk":
                        chunk,

                    "embedding":
                        embedding
                }
            )


save_vector_store(
    records
)

print(
    f"Vector Store created with {len(records)} chunks."
)