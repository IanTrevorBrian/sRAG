# Build the ingestion pipeline - This allows us to add documents, split them into chunks, and grant access to specific users or roles.

from secure_rag.database import get_connection

def add_document(
    document_id,
    organization_id,
    title,
    owner_id,
    content
):
    conn = get_connection()

    conn.execute(
        """
        INSERT INTO documents
        (id, organization_id, title, owner_id)
        VALUES (?, ?, ?, ?)
        """,
        (document_id, organization_id, title, owner_id)
    )

    # Simple MVP chunking.
    # Later we'll implement token-aware chunking.
    chunks = [
        content[i:i + 300]
        for i in range(0, len(content), 300)
    ]

    for chunk in chunks:
        conn.execute(
            """
            INSERT INTO chunks (document_id, content)
            VALUES (?, ?)
            """,
            (document_id, chunk)
        )

    conn.commit()
    conn.close()


def grant_document_access(document_id, user_id=None, role=None):
    if not user_id and not role:
        raise ValueError("A user or role must be specified")

    conn = get_connection()

    conn.execute(
        """
        INSERT INTO document_permissions
        (document_id, user_id, role)
        VALUES (?, ?, ?)
        """,
        (document_id, user_id, role)
    )

    conn.commit()
    conn.close()