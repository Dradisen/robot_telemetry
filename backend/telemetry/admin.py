from django.contrib import admin
from .models import Robot, TelemetryRecord, Alert

admin.site.register(Robot)
admin.site.register(Alert)
admin.site.register(TelemetryRecord)
