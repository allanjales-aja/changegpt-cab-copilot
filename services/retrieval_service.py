import os


KNOWLEDGE_DIR = "knowledge_base"


KEYWORD_MAPPING = {
    "rollback": [
        "rollback_policy.md",
        "production_change_policy.md"
    ],

    "production": [
        "production_change_policy.md",
        "change_enablement.md"
    ],

    "cab": [
        "cab_guidelines.md"
    ],

    "approval": [
        "approval_policy.md",
        "cab_guidelines.md"
    ],

    "risk": [
        "risk_assessment.md",
        "changegpt_risk_model.md"
    ],

    "critical": [
        "risk_assessment.md",
        "changegpt_risk_model.md"
    ]
}


def load_document(filename):

    for root, _, files in os.walk(
        KNOWLEDGE_DIR
    ):

        if filename in files:

            filepath = os.path.join(
                root,
                filename
            )

            with open(
                filepath,
                "r",
                encoding="utf-8"
            ) as file:

                return file.read()

    return ""


def retrieve_knowledge(
    title,
    description,
    system,
    environment,
    downtime,
    rollback
):

    text = (
        f"""
        {title}
        {description}
        {system}
        {environment}
        {downtime}
        {rollback}
        """
    ).lower()

    selected_documents = set()

    for keyword, documents in (
        KEYWORD_MAPPING.items()
    ):

        if keyword in text:

            selected_documents.update(
                documents
            )

    if not selected_documents:

        selected_documents.add(
            "change_enablement.md"
        )

    retrieved_content = []

    for document in selected_documents:

        content = load_document(
            document
        )

        if content:

            retrieved_content.append(
                content
            )

    return "\n\n".join(
        retrieved_content
    )