from django.urls import path
from . import views

urlpatterns = [
    path('robots/', views.RobotListView.as_view()),
    path('robots/<str:robot_id>/telemetry/', views.RobotTelemetryView.as_view()),
    path('alerts/', views.AlertListView.as_view()),
]
