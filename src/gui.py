"""Графический интерфейс эмулятора (tkinter)."""

import tkinter as tk

from sysinfo import window_title

FONT = ("Menlo", 13)
CLOSE_DELAY_MS = 200
BG = "#1e1e1e"
FG = "#e6e6e6"


class App:
    """Окно эмулятора: вывод сверху, строка ввода снизу."""

    def __init__(self, root, shell):
        """Создать виджеты и привязать обработчики."""
        self.root = root
        self.shell = shell
        self.recall = []
        self.recall_pos = 0
        root.title(window_title())
        self.build_widgets()
        self.show_prompt()

    def build_widgets(self):
        """Создать поле вывода, приглашение и строку ввода."""
        self.output = tk.Text(
            self.root, height=24, width=90, state=tk.DISABLED, bg=BG,
            fg=FG, font=FONT, wrap=tk.WORD,
        )
        self.output.pack(fill=tk.BOTH, expand=True)
        bar = tk.Frame(self.root, bg=BG)
        bar.pack(fill=tk.X)
        self.prompt_label = tk.Label(bar, bg=BG, fg="#7fdc7f", font=FONT)
        self.prompt_label.pack(side=tk.LEFT)
        self.entry = tk.Entry(bar, bg=BG, fg=FG, font=FONT,
                              insertbackground=FG, relief=tk.FLAT)
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.entry.bind("<Return>", self.on_enter)
        self.entry.bind("<Up>", self.on_up)
        self.entry.bind("<Down>", self.on_down)
        self.entry.focus_set()

    def show_prompt(self):
        """Обновить текст приглашения."""
        self.prompt_label.config(text=self.shell.prompt())

    def write(self, text):
        """Добавить текст в поле вывода."""
        self.output.config(state=tk.NORMAL)
        self.output.insert(tk.END, text)
        self.output.see(tk.END)
        self.output.config(state=tk.DISABLED)

    def submit(self, line):
        """Показать введённую строку, выполнить её и показать результат."""
        self.write(f"{self.shell.prompt()}{line}\n")
        result = self.shell.execute(line)
        if result.output:
            self.write(result.output + "\n")
        self.show_prompt()
        if not self.shell.running:
            self.root.after(CLOSE_DELAY_MS, self.root.destroy)

    def on_enter(self, _event):
        """Enter: выполнить строку из поля ввода."""
        line = self.entry.get()
        self.entry.delete(0, tk.END)
        if line.strip():
            self.recall.append(line)
        self.recall_pos = len(self.recall)
        self.submit(line)

    def show_recalled(self):
        """Поместить в поле ввода выбранную из истории строку."""
        self.entry.delete(0, tk.END)
        if self.recall_pos < len(self.recall):
            self.entry.insert(0, self.recall[self.recall_pos])

    def on_up(self, _event):
        """Стрелка вверх: предыдущая команда."""
        self.recall_pos = max(self.recall_pos - 1, 0)
        self.show_recalled()

    def on_down(self, _event):
        """Стрелка вниз: следующая команда."""
        self.recall_pos = min(self.recall_pos + 1, len(self.recall))
        self.show_recalled()
