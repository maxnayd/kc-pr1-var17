"""Точка входа: запуск эмулятора оболочки (GUI или headless)."""

import sys
import tkinter as tk

import config
import script
from gui import App
from shell import Shell
from vfs import VfsError, load_vfs


def load_script(options):
    """Прочитать сценарий; при ошибке вернуть (None, сообщение)."""
    if not options.script:
        return [], None
    try:
        return script.read_script(options.script), None
    except OSError as err:
        return None, f"не удалось прочитать сценарий: {err}"


def main(argv=None):
    """Разобрать параметры и запустить эмулятор."""
    options = config.parse_options(argv)
    lines, problem = load_script(options)
    if problem:
        print(f"Ошибка: {problem}", file=sys.stderr)
        return 1
    try:
        vfs = load_vfs(options.vfs) if options.vfs else None
    except VfsError as err:
        print(f"Ошибка загрузки VFS: {err}", file=sys.stderr)
        return 1
    shell = Shell(options.prompt, vfs)
    banner = config.debug_text(options) if options.debug else ""
    if options.headless:
        if banner:
            print(banner)
        script.run_headless(shell, lines, print)
        return 0
    root = tk.Tk()
    App(root, shell, banner, lines)
    root.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
