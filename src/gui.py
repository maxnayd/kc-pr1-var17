"""Графический интерфейс эмулятора (tkinter)."""

import tkinter as tk

import script
from sysinfo import window_title

FONT = ("Menlo", 13)
CLOSE_DELAY_MS = 200
STEP_DELAY_MS = 400
BG = "#1e1e1e"
FG = "#e6e6e6"


class App:
    """Окно эмулятора: вывод сверху, строка ввода снизу."""

    def __init__(self, root, shell, banner="", script_lines=()):
        """Создать виджеты; banner — отладочный текст, затем сценарий."""
        self.root = root
        self.shell = shell
        self.recall = []
        self.recall_pos = 0
        self.script_errors = 0
        self.pending = list(script.iter_commands(script_lines))
        self.has_script = bool(script_lines)
        root.title(window_title())
        self.build_widgets()
        self.show_prompt()
        if banner:
            self.write(banner + "\n")
        root.after(STEP_DELAY_MS, self.script_step)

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
        return result

    def script_step(self):
        """Выполнить очередную строку сценария, имитируя диалог."""
        if self.pending and self.shell.running:
            number, line = self.pending.pop(0)
            result = self.submit(line)
            if not result.ok:
                self.script_errors += 1
                self.write(script.error_note(number, result) + "\n")
            self.root.after(STEP_DELAY_MS, self.script_step)
        elif self.has_script and self.shell.running:
            self.write(script.summary(self.script_errors) + "\n")
            self.has_script = False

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
