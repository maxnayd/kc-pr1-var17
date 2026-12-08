"""Разбор командной строки эмулятора с поддержкой кавычек."""

SINGLE = "'"
DOUBLE = '"'
QUOTES = (SINGLE, DOUBLE)
ESCAPE = "\\"
DOUBLE_ESCAPABLE = (DOUBLE, ESCAPE)


class ParseError(Exception):
    """Ошибка разбора строки (например, незакрытая кавычка)."""


class Splitter:
    """Конечный автомат, делящий строку на аргументы.

    Поддержка: пробелы-разделители, '...' (без экранирования),
    "..." (экранируются \\" и \\\\), \\x вне кавычек, склейка
    a"b c"d в один аргумент, пустые аргументы '' и "".
    """

    def __init__(self, line):
        """Подготовить разбор строки."""
        self.line = line
        self.pos = 0
        self.args = []
        self.buf = []
        self.started = False
        self.quote = None

    def add(self, char):
        """Добавить символ в текущий аргумент."""
        self.buf.append(char)
        self.started = True

    def flush(self):
        """Завершить текущий аргумент, если он начат."""
        if self.started:
            self.args.append("".join(self.buf))
        self.buf = []
        self.started = False

    def escape(self, allowed):
        """Обработать обратную косую черту."""
        if self.pos >= len(self.line):
            raise ParseError("строка оканчивается на '\\'")
        following = self.line[self.pos]
        if allowed is None or following in allowed:
            self.add(following)
            self.pos += 1
        else:
            self.add(ESCAPE)

    def in_quote(self, char):
        """Символ внутри кавычек."""
        if char == self.quote:
            self.quote = None
        elif char == ESCAPE and self.quote == DOUBLE:
            self.escape(DOUBLE_ESCAPABLE)
        else:
            self.add(char)

    def plain(self, char):
        """Символ вне кавычек."""
        if char.isspace():
            self.flush()
        elif char in QUOTES:
            self.quote = char
            self.started = True
        elif char == ESCAPE:
            self.escape(None)
        else:
            self.add(char)

    def run(self):
        """Выполнить разбор и вернуть список аргументов."""
        while self.pos < len(self.line):
            char = self.line[self.pos]
            self.pos += 1
            if self.quote:
                self.in_quote(char)
            else:
                self.plain(char)
        if self.quote:
            raise ParseError(f"незакрытая кавычка {self.quote}")
        self.flush()
        return self.args


def split_line(line):
    """Разделить строку на команду и аргументы с учётом кавычек."""
    return Splitter(line).run()
