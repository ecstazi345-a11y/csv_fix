"""Create one Meeting Agent manager. Password is read interactively and never printed."""

from __future__ import annotations

import getpass
import re

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.management.base import BaseCommand, CommandError

_USERNAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
PERMISSIONS = (
    "meeting_workbench.confirm_meeting_decision",
    "meeting_workbench.execute_meeting_decision",
)


class Command(BaseCommand):
    help = "Create one authorized Meeting Agent manager with explicit decision rights."

    def add_arguments(self, parser) -> None:
        parser.add_argument("--username", required=True)

    def handle(self, *args, **options) -> None:
        username = str(options["username"] or "").strip()
        if not _USERNAME_RE.match(username):
            raise CommandError("username must match the observability identifier rules")
        User = get_user_model()
        if User.objects.filter(username=username).exists():
            raise CommandError("user already exists")
        password = getpass.getpass("Пароль руководителя: ")
        confirm = getpass.getpass("Повторите пароль: ")
        if not password or password != confirm:
            raise CommandError("password was empty or did not match")
        user = User.objects.create_user(username=username, password=password)
        user.is_staff = False
        user.is_superuser = False
        user.save(update_fields=["is_staff", "is_superuser"])
        for dotted in PERMISSIONS:
            app_label, codename = dotted.split(".", 1)
            permission = Permission.objects.get(content_type__app_label=app_label, codename=codename)
            user.user_permissions.add(permission)
        self.stdout.write(f"Создан уполномоченный пользователь {username}.")
