"""Сведения о реальной ОС для заголовка окна."""

import getpass
import os
import socket

TITLE_FORMAT = "Эмулятор - [{user}@{host}]"


def user_name():
    """Имя пользователя ОС."""
    try:
        return getpass.getuser()
    except (KeyError, OSError):
        return os.environ.get("USER", "user")


def host_name():
    """Имя компьютера (до первой точки)."""
    return socket.gethostname().split(".")[0]


def window_title():
    """Заголовок окна: Эмулятор - [username@hostname]."""
    return TITLE_FORMAT.format(user=user_name(), host=host_name())
