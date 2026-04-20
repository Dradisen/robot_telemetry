import asyncio
import logging
from datetime import datetime, timezone

from collections import defaultdict

from django.utils.dateparse import parse_datetime
from django.conf import settings

from asgiref.sync import sync_to_async
from channels.layers import get_channel_layer

from telemetry.services.mqtt_consumer import get_buffer
from telemetry.models import Robot, TelemetryRecord
from telemetry.services import alerts


logger = logging.getLogger(__name__)


async def run_buffer_flusher() -> None:
    while True:
        await asyncio.sleep(settings.BUFFER_FLUSH_INTERVAL_SEC)
        try:
            await flush()
        except Exception as exc:
            logger.error("Ошибка вызова буффера: %s", exc)


async def flush() -> None:
    """Выгрузка в базу из буффера и отправка данных в broadcast"""
    buffer = get_buffer()
    if buffer.empty():
        return

    batch: dict[str, dict] = defaultdict(dict)
    while not buffer.empty():
        try:
            record = buffer.get_nowait()
            robot_id = record["robot_id"]
            
            if robot_id not in batch:
                batch[robot_id].update({"latest": record, "records": []})
            batch[robot_id]["records"].append(record)
            # оставляем только последние записи
            if record["timestamp"] >= batch[robot_id]["latest"]["timestamp"]:
                batch[robot_id]["latest"] = record
        except asyncio.QueueEmpty:
            break

    if not batch:
        return

    robots_latest = {rid: data["latest"] for rid, data in batch.items()}
    all_records = [r for data in batch.values() for r in data["records"]]

    await _persist(robots_latest, all_records)

    await alerts.check_and_alert(robots_latest)

    channel_layer = get_channel_layer()

    if channel_layer:
        robots_payload = {
            rid: {
                "robot_id": rid,
                "battery": rec["battery"],
                "status": rec["status"],
                "timestamp": rec["timestamp"],
            }
            for rid, rec in robots_latest.items()
        }
    
        await channel_layer.group_send(
            "telemetry",
            {"type": "telemetry.update", "robots": robots_payload},
        )


@sync_to_async
def _persist(robots_latest: dict, all_records: list) -> None:
    for robot_id, rec in robots_latest.items():
        Robot.objects.update_or_create(
            robot_id=robot_id,
            defaults={"battery_level": rec["battery"], "status": rec["status"]},
        )

    robot_map = {r.robot_id: r for r in Robot.objects.filter(robot_id__in=robots_latest.keys())}

    telemetry_objs = []
    for rec in all_records:
        robot = robot_map.get(rec["robot_id"])
        if robot is None:
            continue
        ts = parse_datetime(rec["timestamp"]) or datetime.now(timezone.utc)
        telemetry_objs.append(
            TelemetryRecord(
                robot=robot,
                battery_level=rec["battery"],
                status=rec["status"],
                timestamp=ts,
            )
        )

    if telemetry_objs:
        TelemetryRecord.objects.bulk_create(telemetry_objs, batch_size=500)
