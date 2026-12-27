# Build secure retrieval

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from secure_rag.database import get_connection


def search_documents(user_id, query, limit=5):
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

    # Authorization is enforced inside SQL.
    # Unauthorized chunks never enter the result set.
    chunks = conn.execute(
        """
        SELECT c.id, c.content, d.title
        FROM chunks c
        JOIN documents d
            ON d.id = c.document_id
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

    if not chunks:
        return []

    contents = [chunk["content"] for chunk in chunks]

    vectorizer = TfidfVectorizer()
    vectors = vectorizer.fit_transform(contents + [query])

    scores = cosine_similarity(
        vectors[-1],
        vectors[:-1]
    ).flatten()

    ranked = sorted(
        zip(chunks, scores),
        key=lambda item: item[1],
        reverse=True
    )

    return [
        {
            "document": chunk["title"],
            "content": chunk["content"],
            "score": float(score)
        }
        for chunk, score in ranked[:limit]
    ]