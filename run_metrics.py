import json
import time
from contextlib import contextmanager
from contextvars import ContextVar
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

_current = ContextVar("research_metrics", default=None)


@contextmanager
def collect_metrics():
    metrics = {"started_at": datetime.now(timezone.utc).isoformat(), "services": {}}
    token = _current.set(metrics)
    start = time.perf_counter()
    try:
        yield metrics
    finally:
        metrics["duration_seconds"] = round(time.perf_counter() - start, 3)
        _current.reset(token)


def _service(name):
    metrics = _current.get()
    if metrics is None:
        return None
    return metrics["services"].setdefault(name, {
        "attempts": 0, "failures": 0, "retries": 0, "seconds": 0.0,
    })


@contextmanager
def track_call(name):
    stats = _service(name)
    if stats is None:
        yield
        return
    stats["attempts"] += 1
    start = time.perf_counter()
    try:
        yield
    except Exception:
        stats["failures"] += 1
        raise
    finally:
        stats["seconds"] = round(stats["seconds"] + time.perf_counter() - start, 3)


def count_retry(name):
    stats = _service(name)
    if stats is not None:
        stats["retries"] += 1


def save_metrics(metrics, directory="logs"):
    folder = Path(directory)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"run_{uuid4().hex}.json"
    with path.open("x", encoding="utf-8") as file:
        json.dump(metrics, file, indent=2)
    return path
