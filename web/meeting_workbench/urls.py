from django.urls import path

from . import views

urlpatterns = [
    path("login/", views.MeetingLoginView.as_view(), name="meeting_login"),
    path("logout/", views.MeetingLogoutView.as_view(), name="meeting_logout"),
    path("", views.workspace, name="meeting_workbench"),
]
