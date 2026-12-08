"""Ядро эмулятора: разбор команды и её выполнение (этап 1: заглушки)."""

from collections import namedtuple

from cmdparser import ParseError, split_line
from sysinfo import host_name, user_name
from vfs import Vfs

Result = namedtuple("Result", "output ok")

DEFAULT_PROMPT = "{user}@{host}:{cwd}$ "
ROOT_TEXT = "/"


class Shell:
    """Состояние эмулятора и выполнение команд."""

    def __init__(self, prompt=DEFAULT_PROMPT, vfs=None):
        """Создать эмулятор; prompt может содержать {user}, {host}, {cwd}."""
        self.running = True
        self.prompt_template = prompt
        self.vfs = vfs if vfs is not None else Vfs()
        self.commands = {
            "ls": self.cmd_ls,
            "cd": self.cmd_cd,
            "exit": self.cmd_exit,
            "vfs-info": self.cmd_vfs_info,
        }

    def prompt(self):
        """Приглашение к вводу с подстановкой user, host, cwd."""
        text = self.prompt_template
        for key, value in (("{user}", user_name()), ("{host}", host_name()),
                           ("{cwd}", ROOT_TEXT)):
            text = text.replace(key, value)
        return text

    def stub(self, name, args):
        """Заглушка: печатает имя команды и аргументы."""
        return Result(f"{name}: аргументы: {args}", True)

    def cmd_ls(self, args):
        """Заглушка ls."""
        return self.stub("ls", args)

    def cmd_cd(self, args):
        """Заглушка cd."""
        return self.stub("cd", args)

    def cmd_vfs_info(self, args):
        """Служебная команда: сведения о загруженной VFS."""
        dirs, files, total = self.vfs.stats()
        source = self.vfs.source or "(пустая VFS по умолчанию)"
        return Result(
            f"Источник VFS: {source}\n"
            f"Каталогов: {dirs}, файлов: {files}, байт: {total}", True)

    def cmd_exit(self, args):
        """Завершить эмулятор."""
        self.running = False
        return Result("", True)

    def execute(self, line):
        """Выполнить строку; вернуть Result(output, ok)."""
        try:
            words = split_line(line)
        except ParseError as err:
            return Result(f"ошибка разбора: {err}", False)
        if not words:
            return Result("", True)
        handler = self.commands.get(words[0])
        if handler is None:
            return Result(f"{words[0]}: команда не найдена", False)
        return handler(words[1:])
