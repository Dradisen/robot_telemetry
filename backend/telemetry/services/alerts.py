import logging

from asgiref.sync import sync_to_async
from django.conf import settings
from channels.layers import get_channel_layer

from telemetry.models import Robot, Alert

logger = logging.getLogger(__name__)


async def check_and_alert(robots_latest: dict) -> None:
    """Проверяет наличие уровня батареи"""
    low_battery = {
        rid: rec
        for rid, rec in robots_latest.items()
        if rec["battery"] < settings.BATTERY_ALERT_THRESHOLD
    }
    recovered = {
        rid
        for rid, rec in robots_latest.items()
        if rec["battery"] >= settings.BATTERY_ALERT_THRESHOLD
    }

    if recovered:
        await resolve_alerts(recovered)

    if not low_battery:
        return

    new_alerts = await create_alerts(low_battery)

    if new_alerts:
        channel_layer = get_channel_layer()
        if channel_layer:
            for alert_data in new_alerts:
                await channel_layer.group_send(
                    "alerts",
                    {"type": "alert.new", "alert": alert_data},
                )


@sync_to_async
def resolve_alerts(robot_ids: set) -> None:
    """Обновление алертов"""
    robots = Robot.objects.filter(robot_id__in=robot_ids)
    Alert.objects.filter(robot__in=robots, resolved=False).update(resolved=True)


@sync_to_async
def create_alerts(low_battery: dict) -> list:
    """Обновление алертов"""
    new_alerts = []
    for robot_id, rec in low_battery.items():
        robot = Robot.objects.filter(robot_id=robot_id).first()
        if robot is None:
            continue

        already_active = Alert.objects.filter(robot=robot, resolved=False).exists()
        if already_active:
            continue

        alert = Alert.objects.create(robot=robot, battery_level=rec["battery"])
        logger.warning("Внимание! %s: батарея=%.1f%%", robot_id, rec["battery"])
        new_alerts.append({
            "id": alert.id, # type: ignore
            "robot_id": robot_id,
            "battery_level": rec["battery"],
            "created_at": alert.created_at.isoformat(),
        })

    return new_alerts
