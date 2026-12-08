"""Общие средства команд: ошибки, разбор опций, поиск путей."""

from vfs import NOT_DIR, Directory, PathError, node_at, normalize

REASONS = {
    "noent": "No such file or directory",
    "notdir": "Not a directory",
    "notempty": "Directory not empty",
    "busy": "Device or resource busy",
}
OPTION_PREFIX = "-"
END_OF_OPTIONS = "--"


class CommandError(Exception):
    """Ошибка выполнения команды; текст показывается пользователю."""


def split_options(args, allowed, name):
    """Разделить аргументы на опции-флаги и пути."""
    flags, paths, options_done = set(), [], False
    for arg in args:
        if options_done or arg == OPTION_PREFIX or not arg.startswith(
                OPTION_PREFIX):
            paths.append(arg)
        elif arg == END_OF_OPTIONS:
            options_done = True
        else:
            for char in arg[len(OPTION_PREFIX):]:
                if char not in allowed:
                    raise CommandError(
                        f"{name}: invalid option -- '{char}'")
                flags.add(char)
    return flags, paths


def resolve(shell, path, template):
    """Найти узел по пути; template использует {path} и {reason}."""
    parts = normalize(shell.cwd, path)
    try:
        return parts, node_at(shell.vfs, parts)
    except PathError as err:
        raise CommandError(
            template.format(path=path, reason=REASONS[err.kind])) from None


def require_dir(node, path, template):
    """Проверить, что узел — каталог."""
    if not isinstance(node, Directory):
        raise CommandError(
            template.format(path=path, reason=REASONS[NOT_DIR]))
    return node
