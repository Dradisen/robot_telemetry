import asyncio
import json
import logging
import os
import random
from datetime import datetime, timezone

import aiomqtt

logging.basicConfig(level=logging.CRITICAL, format="%(asctime)s %(levelname)s %(message)s")

logger = logging.getLogger(__name__)

MQTT_HOST = os.environ.get("MQTT_HOST", "localhost")
MQTT_PORT = int(os.environ.get("MQTT_PORT", "1883"))
ROBOT_COUNT = int(os.environ.get("ROBOT_COUNT", "20"))
PUBLISH_INTERVAL_MS = int(os.environ.get("PUBLISH_INTERVAL_MS", "100"))
PROBABILITY = 0.002 # рандомно выбирает у кого сажать батарею быстро


class RobotState:
    """Класс по работе с роботом"""

    def __init__(self, robot_id: str):
        self.robot_id = robot_id
        self.battery = random.uniform(40.0, 100.0)
        self.draining = False
        self.status = "active"

    def tick(self):
        if random.random() < PROBABILITY:
            self.draining = True

        if self.draining:
            self.battery = max(0.0, self.battery - random.uniform(2.0, 5.0))
        else:
            self.battery = max(0.0, self.battery - random.uniform(0.01, 0.05))

        if self.battery < 5.0:
            self.status = "critical"
        elif self.battery < 20.0:
            self.status = "low_battery"
        else:
            self.status = "active"

        # перезарядка при нуле
        if self.battery <= 0.0:
            self.battery = random.uniform(80.0, 100.0)
            self.draining = False
            self.status = "active"

    def payload(self) -> bytes:
        return json.dumps({
            "robot_id": self.robot_id,
            "battery": round(self.battery, 2),
            "status": self.status,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }).encode()


async def run_robot(client: aiomqtt.Client, robot: RobotState, interval: float) -> None:
    """Запуск робота"""
    topic = f"robots/{robot.robot_id}/telemetry"
    while True:
        robot.tick()
        await client.publish(topic, robot.payload(), qos=0)
        await asyncio.sleep(interval)


async def main():
    robots = [RobotState(f"Robot-{i:03d}") for i in range(1, ROBOT_COUNT + 1)]
    interval = PUBLISH_INTERVAL_MS / 1000.0
    backoff = 1

    while True:
        try:
            async with aiomqtt.Client(
                hostname=MQTT_HOST,
                port=MQTT_PORT,
                protocol=aiomqtt.ProtocolVersion.V5,
                identifier="telemetry-simulator",
            ) as client:
                logger.info(
                    "Симулятор подключен: публикация [%d] роботов каждые [%dms]",
                    ROBOT_COUNT,
                    PUBLISH_INTERVAL_MS,
                )
                backoff = 1
                await asyncio.gather(*[run_robot(client, r, interval) for r in robots])
        except aiomqtt.MqttError as exc:
            logger.warning("MQTT прерван: %s повтор %ds", exc, backoff)
            await asyncio.sleep(backoff)
            backoff = min(backoff * 2, 30)
        except Exception as exc:
            logger.error("Неожиданная ошибка: %s повтор %ds", exc, backoff)
            await asyncio.sleep(backoff)
            backoff = min(backoff * 2, 30)


if __name__ == "__main__":
    asyncio.run(main())
