"""Тесты этапа 1: разбор кавычек, заглушки, exit, GUI."""

import os
import sys
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))

from cmdparser import ParseError, split_line  # noqa: E402
from shell import Shell  # noqa: E402
from sysinfo import window_title  # noqa: E402


class ParserTest(unittest.TestCase):
    """Разбор аргументов с кавычками."""

    def test_plain(self):
        """Обычные слова и лишние пробелы."""
        self.assertEqual(split_line("  ls   a  b "), ["ls", "a", "b"])
        self.assertEqual(split_line(""), [])

    def test_quotes(self):
        """Двойные и одинарные кавычки."""
        self.assertEqual(split_line('ls "my dir" \'a b\''),
                         ["ls", "my dir", "a b"])

    def test_glue_and_empty(self):
        """Склейка частей и пустые аргументы."""
        self.assertEqual(split_line('a"b c"d'), ["ab cd"])
        self.assertEqual(split_line("x '' \"\""), ["x", "", ""])

    def test_escapes(self):
        """Экранирование внутри и вне кавычек."""
        self.assertEqual(split_line(r'"a \"q\" b"'), ['a "q" b'])
        self.assertEqual(split_line(r"a\ b"), ["a b"])
        self.assertEqual(split_line("'a\\b'"), ["a\\b"])
        self.assertEqual(split_line('"a\\nb"'), ["a\\nb"])

    def test_quote_inside_other(self):
        """Кавычка другого вида внутри кавычек — обычный символ."""
        self.assertEqual(split_line('"it\'s"'), ["it's"])

    def test_errors(self):
        """Незакрытая кавычка и висящий слеш."""
        for bad in ('ls "abc', "ls 'abc", "ls abc\\"):
            with self.subTest(bad=bad):
                with self.assertRaises(ParseError):
                    split_line(bad)


class ShellTest(unittest.TestCase):
    """Команды-заглушки и exit."""

    def test_stubs(self):
        """ls и cd выводят имя и аргументы."""
        shell = Shell()
        self.assertEqual(shell.execute('ls "a b" c').output,
                         "ls: аргументы: ['a b', 'c']")
        self.assertEqual(shell.execute("cd /").output,
                         "cd: аргументы: ['/']")

    def test_errors(self):
        """Неизвестная команда и ошибка разбора."""
        shell = Shell()
        self.assertFalse(shell.execute("foo").ok)
        self.assertIn("не найдена", shell.execute("foo").output)
        self.assertFalse(shell.execute('ls "x').ok)

    def test_exit(self):
        """exit останавливает эмулятор."""
        shell = Shell()
        shell.execute("exit")
        self.assertFalse(shell.running)

    def test_empty_line(self):
        """Пустая строка ничего не делает."""
        self.assertTrue(Shell().execute("   ").ok)


class TitleTest(unittest.TestCase):
    """Заголовок окна."""

    def test_title(self):
        """Формат: Эмулятор - [user@host]."""
        title = window_title()
        self.assertTrue(title.startswith("Эмулятор - ["))
        self.assertIn("@", title)


if __name__ == "__main__":
    unittest.main()
