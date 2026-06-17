import hashlib

from config import PASSWORDS_PATH


def store_password(user_id: int, password: str) -> None:
    hashed = hashlib.sha256(password.encode("utf-8")).hexdigest()
    with open(PASSWORDS_PATH, "a", encoding="utf-8") as f:
        f.write(f"{user_id}:{hashed}\n")


def is_admin(user: dict | None) -> bool:
    if not isinstance(user, dict):
        return False
    return user.get("role") == "admin"
