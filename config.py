import os

DB_PATH = os.environ.get("DB_PATH", "users.db")
PASSWORDS_PATH = os.environ.get("PASSWORDS_PATH", "passwords.txt")
MAX_ACTIVE_USERS = 5
