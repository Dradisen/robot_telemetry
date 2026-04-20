from rest_framework import generics
from rest_framework.response import Response
from rest_framework.views import APIView

from telemetry.models import Robot, TelemetryRecord, Alert
from telemetry.serializers import RobotResponse, TelemetryRecordResponse, AlertResponse


class RobotListView(generics.ListAPIView):
    queryset = Robot.objects.all().order_by('robot_id')
    serializer_class = RobotResponse

class AlertListView(generics.ListAPIView):
    queryset = Alert.objects.filter(resolved=False).select_related('robot')
    serializer_class = AlertResponse

class RobotTelemetryView(APIView):

    def get(self, request, robot_id):
        robot = generics.get_object_or_404(Robot, robot_id=robot_id)
        # TODO: необходима пагинация. Сделано нагло, не хватило времени.
        records = TelemetryRecord.objects.filter(robot=robot)[:100]
        return Response(TelemetryRecordResponse(records, many=True).data)



