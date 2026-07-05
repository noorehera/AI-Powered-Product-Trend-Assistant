from celery import Celery
from app.core.config import settings

celery_app = Celery(
    "trend_assistant",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)

celery_app.conf.update(task_serializer="json", result_serializer="json", accept_content=["json"])

@celery_app.task(name="extract_product_batch")
def extract_product_batch(product_ids: list[int]) -> dict:
    return {"processed": len(product_ids), "status": "completed"}
