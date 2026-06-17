import threading


def long_running_task(n: int) -> int:
    result = 0
    for i in range(n):
        result += i * i
    return result


def run_long_running_task_in_thread(n: int) -> threading.Thread:
    def worker():
        long_running_task(n)

    t = threading.Thread(target=worker, daemon=True)
    t.start()
    return t
