import secrets
from services.connection import get_db, hash_password, verify_password


def create_session_token(username):
    token = secrets.token_urlsafe(32)
    conn = get_db()
    try:
        with conn:
            with conn.cursor() as cursor:
                cursor.execute("DELETE FROM user_sessions WHERE expires_at < CURRENT_TIMESTAMP")
                cursor.execute(
                    """INSERT INTO user_sessions (token, username, expires_at) 
                       VALUES (%s, %s, CURRENT_TIMESTAMP + INTERVAL '24 hours')""",
                    (token, username)
                )
        return token
    finally:
        conn.close()


def validate_session_token(token):
    if not token:
        return None
    conn = get_db()
    try:
        with conn.cursor() as cursor:
            cursor.execute('''
                SELECT u.username, u.balance, u.user_type, u.school_id, u.class_id,
                       COALESCE(u.is_active, TRUE) AS is_active
                FROM user_sessions s
                JOIN users u ON s.username = u.username
                WHERE s.token = %s AND s.expires_at > CURRENT_TIMESTAMP
            ''', (token,))
            user = cursor.fetchone()
            if user and bool(user["is_active"]):
                return {
                    "username": user["username"],
                    "balance": float(user["balance"]),
                    "user_type": user["user_type"],
                    "school_id": user["school_id"],
                    "class_id": user["class_id"]
                }
        return None
    finally:
        conn.close()


def delete_session_token(token):
    if not token:
        return
    conn = get_db()
    try:
        with conn:
            with conn.cursor() as cursor:
                cursor.execute("DELETE FROM user_sessions WHERE token = %s", (token,))
    finally:
        conn.close()


def is_user_active(username):
    if not username:
        return False
    conn = get_db()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT COALESCE(is_active, TRUE) AS is_active FROM users WHERE username = %s",
                (username.strip(),)
            )
            row = cursor.fetchone()
            return bool(row["is_active"]) if row else False
    finally:
        conn.close()


def verify_user_password(username, password):
    if not username or not password:
        return False
    conn = get_db()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT salt, password_hash FROM users WHERE username = %s",
                (username.strip(),)
            )
            user = cursor.fetchone()
            if not user:
                return False
            return verify_password(user["salt"], user["password_hash"], password)
    finally:
        conn.close()


def login_user(username, password):
    username = username.strip()
    conn = get_db()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """SELECT username, salt, password_hash, balance, user_type, school_id, class_id,
                          COALESCE(is_active, TRUE) AS is_active
                   FROM users WHERE username = %s""",
                (username,)
            )
            user = cursor.fetchone()

            if user and verify_password(user["salt"], user["password_hash"], password):
                if not bool(user["is_active"]):
                    return False, "Sua conta está inativa. Entre em contato com o administrador."
                return True, {
                    "username": user["username"],
                    "balance": float(user["balance"]),
                    "user_type": user["user_type"],
                    "school_id": user["school_id"],
                    "class_id": user["class_id"]
                }
        return False, "Usuário ou senha incorretos."
    finally:
        conn.close()


def change_password(username, old_pass, new_pass):
    conn = get_db()
    try:
        with conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """SELECT salt, password_hash, user_type, COALESCE(welcome_bonus_claimed, FALSE) AS welcome_bonus_claimed
                       FROM users
                       WHERE username = %s
                       FOR UPDATE""",
                    (username,)
                )
                user = cursor.fetchone()

                if not user or not verify_password(user["salt"], user["password_hash"], old_pass):
                    return False, "Senha atual incorreta."
                if len(new_pass) < 4:
                    return False, "A nova senha deve ter pelo menos 4 caracteres."
                if new_pass == old_pass:
                    return False, "A nova senha deve ser diferente da senha atual."

                new_salt, new_hash = hash_password(new_pass)
                award_bonus = (user["user_type"] == 1 and not bool(user["welcome_bonus_claimed"]))

                if award_bonus:
                    cursor.execute(
                        """UPDATE users
                           SET salt = %s, password_hash = %s, balance = COALESCE(balance, 0) + %s, welcome_bonus_claimed = TRUE
                           WHERE username = %s""",
                        (new_salt, new_hash, 100.0, username)
                    )
                    cursor.execute(
                        "INSERT INTO transactions (sender, receiver, amount, description) VALUES (%s, %s, %s, %s)",
                        ("SISTEMA", username, 100.0, "Bônus de boas-vindas")
                    )
                    return True, "Senha alterada com sucesso! Você recebeu 100.00 B+ de bônus de boas-vindas!"

                cursor.execute(
                    "UPDATE users SET salt = %s, password_hash = %s WHERE username = %s",
                    (new_salt, new_hash, username)
                )
                return True, "Senha alterada com sucesso!"
    except Exception as e:
        return False, f"Erro ao alterar senha: {str(e)}"
    finally:
        conn.close()
