import json
from dataclasses import asdict, dataclass
from typing import List, Optional

from database import db_connection


@dataclass
class User:
    id: int
    name: str
    tags: List[str]

    def to_dict(self) -> dict:
        return asdict(self)


class UserRepository:
    @staticmethod
    def _row_to_user(row: tuple) -> User:
        user_id, name, tags_json = row
        return User(id=user_id, name=name, tags=json.loads(tags_json))

    @staticmethod
    def create(name: str, tags: List[str]) -> int:
        with db_connection() as conn:
            cur = conn.execute(
                "INSERT INTO users (name, tags) VALUES (?, ?)",
                (name, json.dumps(tags)),
            )
            return int(cur.lastrowid)

    @staticmethod
    def get_by_id(user_id: int) -> Optional[User]:
        with db_connection() as conn:
            cur = conn.execute(
                "SELECT id, name, tags FROM users WHERE id = ?",
                (user_id,),
            )
            row = cur.fetchone()

        if not row:
            return None
        return UserRepository._row_to_user(row)

    @staticmethod
    def get_by_name(name: str) -> Optional[User]:
        with db_connection() as conn:
            cur = conn.execute(
                "SELECT id, name, tags FROM users WHERE name = ?",
                (name,),
            )
            row = cur.fetchone()

        if not row:
            return None
        return UserRepository._row_to_user(row)
