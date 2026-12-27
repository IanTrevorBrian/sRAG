# Build the permission engine

from secure_rag.database import get_connection


def get_authorized_documents(user_id):
    conn = get_connection()

    user = conn.execute(
        """
        SELECT id, organization_id, role
        FROM users
        WHERE id = ?
        """,
        (user_id,)
    ).fetchone()

    if user is None:
        conn.close()
        return []

    documents = conn.execute(
        """
        SELECT DISTINCT d.id
        FROM documents d
        WHERE d.organization_id = ?
        AND (
            d.owner_id = ?
            OR EXISTS (
                SELECT 1
                FROM document_permissions p
                WHERE p.document_id = d.id
                AND (
                    p.user_id = ?
                    OR p.role = ?
                )
            )
        )
        """,
        (
            user["organization_id"],
            user_id,
            user_id,
            user["role"]
        )
    ).fetchall()

    conn.close()

    return [doc["id"] for doc in documents]