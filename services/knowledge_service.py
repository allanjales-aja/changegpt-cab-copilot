import os


KNOWLEDGE_DIR = (
    "knowledge_base"
)


def load_knowledge():

    knowledge = []

    for root, _, files in os.walk(
        KNOWLEDGE_DIR
    ):

        for file in files:

            if file.endswith(".md"):

                filepath = os.path.join(
                    root,
                    file
                )

                with open(
                    filepath,
                    "r",
                    encoding="utf-8"
                ) as content:

                    knowledge.append(
                        content.read()
                    )

    return "\n\n".join(
        knowledge
    )