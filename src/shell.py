"""Ядро эмулятора: разбор команды и её выполнение."""

import datetime
from collections import namedtuple

from cmdparser import ParseError, split_line
from commands_common import CommandError
from commands_fs import cmd_cd, cmd_ls, cmd_rmdir, cmd_tree
from commands_misc import cmd_cal, cmd_exit, cmd_history, cmd_vfs_info
from sysinfo import host_name, user_name
from vfs import Vfs

Result = namedtuple("Result", "output ok")

DEFAULT_PROMPT = "{user}@{host}:{cwd}$ "
COMMANDS = {
    "ls": cmd_ls,
    "cd": cmd_cd,
    "tree": cmd_tree,
    "rmdir": cmd_rmdir,
    "cal": cmd_cal,
    "history": cmd_history,
    "vfs-info": cmd_vfs_info,
    "exit": cmd_exit,
}


class Shell:
    """Состояние эмулятора и выполнение команд."""

    def __init__(self, prompt=DEFAULT_PROMPT, vfs=None,
                 today=datetime.date.today):
        """Создать эмулятор; prompt может содержать {user}, {host}, {cwd}."""
        self.running = True
        self.prompt_template = prompt
        self.vfs = vfs if vfs is not None else Vfs()
        self.today = today
        self.cwd = ()
        self.oldpwd = None
        self.history = []

    def cwd_text(self, parts=None):
        """Текущий (или заданный) каталог в виде /a/b."""
        return "/" + "/".join(self.cwd if parts is None else parts)

    def prompt(self):
        """Приглашение к вводу с подстановкой user, host, cwd."""
        text = self.prompt_template
        for key, value in (("{user}", user_name()), ("{host}", host_name()),
                           ("{cwd}", self.cwd_text())):
            text = text.replace(key, value)
        return text

    def execute(self, line):
        """Выполнить строку; вернуть Result(output, ok)."""
        if line.strip():
            self.history.append(line.strip())
        try:
            words = split_line(line)
        except ParseError as err:
            return Result(f"ошибка разбора: {err}", False)
        if not words:
            return Result("", True)
        handler = COMMANDS.get(words[0])
        if handler is None:
            return Result(f"{words[0]}: команда не найдена", False)
        try:
            return Result(*handler(self, words[1:]))
        except CommandError as err:
            return Result(str(err), False)
