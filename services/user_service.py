from typing import List, Optional

from models.user import User, UserRepository


def add_user(name: str, tags: Optional[List[str]] = None) -> int:
    """Добавляет пользователя. К тегам автоматически добавляется 'new'."""
    user_tags = list(tags or [])
    user_tags.append("new")
    return UserRepository.create(name, user_tags)


def get_user_by_id(user_id: int) -> Optional[User]:
    return UserRepository.get_by_id(user_id)


def get_user_by_name(name: str) -> Optional[User]:
    return UserRepository.get_by_name(name)
