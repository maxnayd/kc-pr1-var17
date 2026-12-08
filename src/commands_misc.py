"""Прочие команды: cal, history, vfs-info, exit."""

import calendar

from commands_common import CommandError

MIN_MONTH, MAX_MONTH = 1, 12
MIN_YEAR, MAX_YEAR = 1, 9999
NO_ARGS = 0
ONE_ARG = 1
TWO_ARGS = 2
INDEX_WIDTH = 5
YEAR_COLUMN_GAP = 4
CALENDAR = calendar.TextCalendar(firstweekday=calendar.SUNDAY)


def parse_number(text, name, low, high):
    """Целое число в диапазоне [low, high] или CommandError."""
    try:
        value = int(text)
    except ValueError:
        raise CommandError(f"cal: illegal {name} value: '{text}'") from None
    if value < low or value > high:
        raise CommandError(
            f"cal: illegal {name} value: use {low}-{high}")
    return value


def format_month(year, month):
    """Календарь месяца в стиле UNIX cal (неделя с воскресенья)."""
    text = CALENDAR.formatmonth(year, month)
    return "\n".join(line.rstrip() for line in text.splitlines())


def format_year(year):
    """Календарь года (3 месяца в ряд)."""
    text = CALENDAR.formatyear(year, 2, 1, YEAR_COLUMN_GAP, 3)
    return "\n".join(line.rstrip() for line in text.splitlines())


def cmd_cal(shell, args):
    """cal [[месяц] год]: календарь; без аргументов — текущий месяц."""
    if len(args) > TWO_ARGS:
        raise CommandError("cal: too many arguments")
    if len(args) == NO_ARGS:
        today = shell.today()
        return format_month(today.year, today.month), True
    if len(args) == ONE_ARG:
        year = parse_number(args[0], "year", MIN_YEAR, MAX_YEAR)
        return format_year(year), True
    month = parse_number(args[0], "month", MIN_MONTH, MAX_MONTH)
    year = parse_number(args[1], "year", MIN_YEAR, MAX_YEAR)
    return format_month(year, month), True


def cmd_history(shell, args):
    """history [N | -c]: список введённых команд, -c — очистить."""
    if args == ["-c"]:
        shell.history.clear()
        return "", True
    if len(args) > ONE_ARG:
        raise CommandError("history: too many arguments")
    entries = list(enumerate(shell.history, start=1))
    if args:
        if not args[0].isdigit():
            raise CommandError(
                f"history: {args[0]}: numeric argument required")
        count = int(args[0])
        entries = entries[len(entries) - count:] if count else []
    return "\n".join(f"{n:>{INDEX_WIDTH}}  {line}"
                     for n, line in entries), True


def cmd_vfs_info(shell, args):
    """Служебная команда: сведения о загруженной VFS."""
    dirs, files, total = shell.vfs.stats()
    source = shell.vfs.source or "(пустая VFS по умолчанию)"
    return (f"Источник VFS: {source}\n"
            f"Каталогов: {dirs}, файлов: {files}, байт: {total}"), True


def cmd_exit(shell, args):
    """Завершить эмулятор."""
    shell.running = False
    return "", True
