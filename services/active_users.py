import threading
import time
from typing import List

from config import MAX_ACTIVE_USERS

_active_users: List[int] = []
_active_users_lock = threading.Lock()


def set_active(user_id: int) -> None:
    time.sleep(0.1)
    with _active_users_lock:
        _active_users.append(user_id)
        while len(_active_users) > MAX_ACTIVE_USERS:
            _active_users.pop(0)


def get_active_users_snapshot() -> List[int]:
    with _active_users_lock:
        return list(_active_users)
