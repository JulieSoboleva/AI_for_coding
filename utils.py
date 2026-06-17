"""Фасад для обратной совместимости. Импортируйте из конкретных модулей в новом коде."""

import os
import threading
from typing import List

from config import DB_PATH, MAX_ACTIVE_USERS, PASSWORDS_PATH
from database import init_db
from services.active_users import get_active_users_snapshot, set_active
from services.auth import is_admin, store_password
from services.tasks import long_running_task, run_long_running_task_in_thread
from services.user_service import add_user, get_user_by_id, get_user_by_name

__all__ = [
    "DB_PATH",
    "PASSWORDS_PATH",
    "MAX_ACTIVE_USERS",
    "init_db",
    "add_user",
    "get_user_by_id",
    "get_user_by_name",
    "store_password",
    "is_admin",
    "set_active",
    "get_active_users_snapshot",
    "long_running_task",
    "run_long_running_task_in_thread",
    "self_test",
]


def self_test() -> None:
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    if os.path.exists(PASSWORDS_PATH):
        os.remove(PASSWORDS_PATH)

    init_db()
    userid = add_user("testuser", tags=["starter"])
    assert isinstance(userid, int)

    user = get_user_by_name("testuser")
    assert user is not None
    assert user.name == "testuser"
    assert "new" in user.tags

    assert is_admin({"role": "admin"}) is True
    assert is_admin({"role": "user"}) is False
    assert is_admin(None) is False

    set_active(userid)
    snapshot = get_active_users_snapshot()
    assert userid in snapshot

    store_password(userid, "secretpassword")
    assert os.path.exists(PASSWORDS_PATH)

    print("self_test passed")


if __name__ == "__main__":
    self_test()
    threads: List[threading.Thread] = []
    for i in range(5):
        t = threading.Thread(target=set_active, args=(i,))
        t.start()
        threads.append(t)
    for t in threads:
        t.join()
    print("Active users snapshot:", get_active_users_snapshot())
