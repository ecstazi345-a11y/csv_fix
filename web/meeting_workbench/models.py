"""Permission holder for Meeting Agent decisions. No business table is created."""

from django.db import models


class MeetingDecisionAccess(models.Model):
    class Meta:
        managed = False
        default_permissions = ()
        permissions = (
            ("confirm_meeting_decision", "Can confirm or reject Meeting Agent decisions"),
            ("execute_meeting_decision", "Can execute or verify Meeting Agent decisions"),
        )
