"""Hidden password prompts. The secret is never printed or stored."""

from __future__ import annotations

import getpass


def prompt_console_password() -> str:
    return getpass.getpass("Пароль приложения Яндекс 360 (ввод скрыт): ")


def prompt_gui_password() -> str:
    """Windows GUI prompt with masked input and clipboard paste support."""
    import tkinter as tk
    from tkinter import simpledialog

    root = tk.Tk()
    root.withdraw()
    try:
        root.attributes("-topmost", True)
    except tk.TclError:
        pass
    try:
        value = simpledialog.askstring(
            title="DYNAMIS · Meeting Agent",
            prompt="Пароль приложения Яндекс 360:",
            show="*",
            parent=root,
        )
    finally:
        root.destroy()
    if value is None:
        return ""
    return value
