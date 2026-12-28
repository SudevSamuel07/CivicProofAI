"""Redis-backed evaluation queue. Tasks accept opaque scenario IDs only."""

import os, time, uuid
from celery import Celery
from redis import Redis
from opentelemetry.propagate import inject, extract
from . import tracer


def build(evaluator, url=None, client=None):
    broker = url or os.environ["REDIS_URL"]
    queue = Celery("agentproof", broker=broker)
    queue.conf.update(
        task_acks_late=True,
        worker_prefetch_multiplier=1,
        task_reject_on_worker_lost=True,
        task_soft_time_limit=45,
        task_time_limit=55,
        broker_transport_options={"visibility_timeout": 120},
        accept_content=["json"],
    )
    db = client if client is not None else Redis.from_url(broker, decode_responses=True)

    @queue.task(bind=True, name="agentproof.evaluate", max_retries=2)
    def evaluate(self, key, index, carrier):
        import json

        result = "ap:result:" + key
        if db.exists(result):
            return "duplicate"
        lock = db.lock("ap:lock:" + key, timeout=75, blocking_timeout=1)
        if not lock.acquire():
            raise self.retry(countdown=40)
        try:
            if db.exists(result):
                return "duplicate"
            with tracer.start_as_current_span("evaluation", context=extract(carrier)):
                value = evaluator(index)
                db.set(result, json.dumps(value), nx=True, ex=86400)
                return "completed"
        except Exception as exc:
            if self.request.retries >= 2:
                db.lpush(
                    "ap:dead", json.dumps({"key": key, "error": type(exc).__name__})
                )
                raise
            raise self.retry(exc=exc, countdown=2**self.request.retries)
        finally:
            if lock.owned():
                lock.release()

    def submit(index, batch):
        key = f"{batch}:{index}"
        with tracer.start_as_current_span("submit"):
            carrier = {}
            inject(carrier)
            evaluate.delay(key, index, carrier)
        return key

    return queue, submit
