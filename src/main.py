"""Точка входа: запуск графического эмулятора оболочки."""

import tkinter as tk

from gui import App
from shell import Shell


def main():
    """Создать окно и запустить цикл событий."""
    root = tk.Tk()
    App(root, Shell())
    root.mainloop()


if __name__ == "__main__":
    main()
