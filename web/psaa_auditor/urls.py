from django.urls import path

from . import views

urlpatterns = [
    path("", views.workspace, name="psaa_workspace"),
    path("start/", views.start_audit, name="psaa_start"),
    path("runs/<str:run_id>/", views.run_status, name="psaa_run"),
    path("artifacts/<str:artifact_id>/", views.artifact_detail, name="psaa_artifact"),
]
