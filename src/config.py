"""Параметры командной строки эмулятора."""

import argparse
from collections import namedtuple

from shell import DEFAULT_PROMPT

Options = namedtuple("Options", "vfs prompt script debug headless")


def build_parser():
    """Создать разборщик аргументов командной строки."""
    parser = argparse.ArgumentParser(
        description="Эмулятор оболочки ОС (вар. 17)"
    )
    parser.add_argument("--vfs", help="путь к физическому расположению VFS")
    parser.add_argument(
        "--prompt", default=DEFAULT_PROMPT,
        help="приглашение к вводу ({user}, {host}, {cwd})",
    )
    parser.add_argument("--script", help="путь к стартовому скрипту")
    parser.add_argument("--debug", action="store_true",
                        help="отладочный вывод параметров при запуске")
    parser.add_argument("--headless", action="store_true",
                        help="без окна: выполнить скрипт в консоли")
    return parser


def parse_options(argv=None):
    """Разобрать аргументы и вернуть Options."""
    args = build_parser().parse_args(argv)
    return Options(args.vfs, args.prompt, args.script, args.debug,
                   args.headless)


def debug_text(options):
    """Все заданные параметры в формате ключ-значение."""
    lines = ["[debug] параметры запуска:"]
    for key, value in options._asdict().items():
        lines.append(f"[debug]   {key} = {value!r}")
    return "\n".join(lines)
