from services.vector_store_service import (
    load_vector_store
)

data = load_vector_store()

print(
    f"Records: {len(data)}"
)

print(
    f"Chunks available: {len(data)}"
)

for record in data[:3]:

    print(
        record["document"]
    )

documents = set()

for record in data:

    documents.add(
        record["document"]
    )

print(
    sorted(documents)
)

print(
    data[0]["document"]
)

print(
    len(data[0]["embedding"])
)

print(
    type(data[0]["embedding"][0])
)