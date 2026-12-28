from django.urls import include, path

urlpatterns = [
    path("", include("dynamis.urls")),
    path("psaa/", include("psaa_auditor.urls")),
    path("meeting/", include("meeting_workbench.urls")),
]
