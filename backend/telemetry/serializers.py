from rest_framework import serializers

from telemetry.models import Robot, TelemetryRecord, Alert


class RobotResponse(serializers.ModelSerializer):
    class Meta:
        model = Robot
        fields = ('id', 'robot_id', 'battery_level', 'status', 'last_seen')


class TelemetryRecordResponse(serializers.ModelSerializer):
    class Meta:
        model = TelemetryRecord
        fields = ('id', 'battery_level', 'status', 'timestamp')


class AlertResponse(serializers.ModelSerializer):
    robot_id = serializers.CharField(source='robot.robot_id', read_only=True)

    class Meta:
        model = Alert
        fields = ('id', 'robot_id', 'battery_level', 'created_at', 'resolved')
