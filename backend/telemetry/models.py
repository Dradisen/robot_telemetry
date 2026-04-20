from django.db import models



class Robot(models.Model):
    robot_id = models.CharField(max_length=64, unique=True, verbose_name='ID Робота')
    last_seen = models.DateTimeField(auto_now=True, verbose_name='Последнее обновление')
    status = models.CharField(max_length=32, default='unknown', verbose_name='Статус')
    battery_level = models.FloatField(default=0.0, verbose_name='Уровень батареи')

    def __str__(self):
        return self.robot_id

    class Meta:
        verbose_name = 'Робот'
        verbose_name_plural = 'Роботы'


class TelemetryRecord(models.Model):
    robot = models.ForeignKey(Robot, verbose_name='Робот', on_delete=models.CASCADE, related_name='telemetry')
    battery_level = models.FloatField(verbose_name='Уровень батареи')
    status = models.CharField(max_length=31, verbose_name='Статус')
    timestamp = models.DateTimeField(verbose_name='Дата сбора')

    class Meta:
        verbose_name = 'Запись телеметрии'
        verbose_name_plural = 'Записи телеметрии'
        indexes = [models.Index(fields=['robot', '-timestamp'])]

    def __str__(self):
        return f"{self.robot.robot_id} [{self.timestamp}]"


class Alert(models.Model):
    robot = models.ForeignKey(Robot, verbose_name='Робот', on_delete=models.CASCADE, related_name='alerts')
    created_at = models.DateTimeField(verbose_name='Дата создания', auto_now_add=True)
    battery_level = models.FloatField(verbose_name='Уровень батареи')
    resolved = models.BooleanField(default=False)

    class Meta:
        verbose_name = 'Тревога'
        verbose_name_plural = 'Тревоги'

    def __str__(self):
        return f"Внимание: id=[{self.robot.robot_id}] батарея=[{self.battery_level}%]"
