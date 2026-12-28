from django.urls import path

from . import views

urlpatterns = [
    path("", views.workspace, name="meeting_workbench"),
]
