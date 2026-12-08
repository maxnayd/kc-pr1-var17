"""Ядро эмулятора: разбор команды и её выполнение (этап 1: заглушки)."""

from collections import namedtuple

from cmdparser import ParseError, split_line

Result = namedtuple("Result", "output ok")

PROMPT = "$ "


class Shell:
    """Состояние эмулятора и выполнение команд."""

    def __init__(self):
        """Создать эмулятор с таблицей команд."""
        self.running = True
        self.commands = {
            "ls": self.cmd_ls,
            "cd": self.cmd_cd,
            "exit": self.cmd_exit,
        }

    def prompt(self):
        """Приглашение к вводу."""
        return PROMPT

    def stub(self, name, args):
        """Заглушка: печатает имя команды и аргументы."""
        return Result(f"{name}: аргументы: {args}", True)

    def cmd_ls(self, args):
        """Заглушка ls."""
        return self.stub("ls", args)

    def cmd_cd(self, args):
        """Заглушка cd."""
        return self.stub("cd", args)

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
