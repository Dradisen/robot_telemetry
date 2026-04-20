import asyncio
import json
import logging
from datetime import datetime, timezone

import aiomqtt
from django.conf import settings

logger = logging.getLogger(__name__)


_message_queue: asyncio.Queue | None = None


def get_buffer() -> asyncio.Queue:
    """Буфер данных"""
    global _message_queue
    if _message_queue is None:
        _message_queue = asyncio.Queue(maxsize=10000)
    return _message_queue


async def run_mqtt_consumer() -> None:
    """Запускает consumer MQTT"""
    
    buffer = get_buffer()
    backoff = 1

    while True:
        try:
            async with aiomqtt.Client(
                hostname=settings.MQTT_HOST,
                port=settings.MQTT_PORT,
                protocol=aiomqtt.ProtocolVersion.V5,
                identifier="django-telemetry-consumer",
            ) as client:
                logger.info("Соединение с MQTT %s:%s", settings.MQTT_HOST, settings.MQTT_PORT)
                backoff = 1
                await client.subscribe(settings.TELEMETRY_TOPIC)
                logger.info("Подписка MQTT: %s", settings.TELEMETRY_TOPIC)
                async for message in client.messages:
                    # logger.info("RAW MQTT: topic=%s payload=%s", message.topic, message.payload)
                    await _handle_message(message, buffer)
        except aiomqtt.MqttError as exc:
            logger.warning("Потеряно соединение MQTT: %s. Повтор %ds", exc, backoff)
            await asyncio.sleep(backoff)
            backoff = min(backoff * 2, 60)
        except Exception as exc:
            logger.error("Неожиданная ошибка MQTT: %s. Повтор %ds", exc, backoff)
            await asyncio.sleep(backoff)
            backoff = min(backoff * 2, 60)


async def _handle_message(message: aiomqtt.Message, buffer: asyncio.Queue) -> None:
    """Обработка сообщения и пушим в очередь"""
    try:
        payload = json.loads(message.payload.decode())
        robot_id = payload.get("robot_id") or str(message.topic).split("/")[1]
        record = {
            "robot_id": robot_id,
            "battery": float(payload["battery"]),
            "status": str(payload.get("status", "unknown")),
            "timestamp": payload.get("timestamp") or datetime.now(timezone.utc).isoformat(),
        }
        try:
            buffer.put_nowait(record)
        except asyncio.QueueFull:
            logger.warning("Очередь переполнена")
            buffer.get_nowait()
            buffer.put_nowait(record)
    except (KeyError, ValueError, json.JSONDecodeError) as exc:
        logger.warning("Ошибка MQTT: %s — %s", message.payload, exc)
