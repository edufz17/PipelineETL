from database.connection import get_connection


def get_user_by_username(username: str) -> tuple[str, str] | None:
    with get_connection() as conn:
        return conn.execute(
            """
            SELECT password_hash, role
            FROM users
            WHERE username = %s
            """,
            (username,),
        ).fetchone()
