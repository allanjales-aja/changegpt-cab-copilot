import json


VECTOR_STORE_FILE = (
    "data/vector_store.json"
)


def save_vector_store(
    data
):

    with open(
        VECTOR_STORE_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            data,
            file,
            ensure_ascii=False,
            indent=4
        )


def load_vector_store():

    with open(
        VECTOR_STORE_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)