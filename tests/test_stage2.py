"""Тесты этапа 2: параметры, сценарии, пропуск ошибок."""

import os
import sys
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))

import config  # noqa: E402
import script  # noqa: E402
from shell import Shell  # noqa: E402


class OptionsTest(unittest.TestCase):
    """Разбор параметров командной строки."""

    def test_defaults(self):
        """Без аргументов всё по умолчанию."""
        options = config.parse_options([])
        self.assertIsNone(options.vfs)
        self.assertIsNone(options.script)
        self.assertFalse(options.debug)

    def test_all(self):
        """Все параметры."""
        options = config.parse_options(
            ["--vfs", "a.json", "--prompt", "> ", "--script", "s.emu",
             "--debug", "--headless"])
        self.assertEqual(options.vfs, "a.json")
        self.assertEqual(options.prompt, "> ")
        self.assertTrue(options.debug and options.headless)

    def test_debug_text(self):
        """Отладочный вывод содержит каждый параметр."""
        text = config.debug_text(config.parse_options(["--vfs", "x"]))
        for key in ("vfs", "prompt", "script", "debug", "headless"):
            self.assertIn(key, text)

    def test_prompt_placeholders(self):
        """Подстановка {user}, {host}, {cwd}."""
        prompt = Shell("{user}@{host}:{cwd}% ").prompt()
        self.assertNotIn("{", prompt)
        self.assertTrue(prompt.endswith(":/% "))


class ScriptTest(unittest.TestCase):
    """Выполнение сценариев."""

    def test_iter_commands(self):
        """Пустые строки и # пропускаются, номера сохраняются."""
        lines = ["# c", "", "ls", "  ", "cd /"]
        self.assertEqual([n for n, _ in script.iter_commands(lines)], [3, 5])

    def test_errors_are_skipped(self):
        """Ошибочные строки пропускаются, остальные выполняются."""
        out = []
        count = script.run_headless(
            Shell("> "), ["ls", "bad", 'ls "x', "cd /"], out.append)
        self.assertEqual(count, 2)
        self.assertTrue(any("строке 2" in line for line in out))
        self.assertTrue(any("строке 3" in line for line in out))
        self.assertIn("cd: аргументы: ['/']", out)

    def test_exit_stops_script(self):
        """exit завершает сценарий."""
        out = []
        script.run_headless(Shell("> "), ["exit", "ls"], out.append)
        self.assertNotIn("> ls", out)

    def test_echo_shows_input_and_output(self):
        """В диалоге виден и ввод, и вывод."""
        out = []
        script.run_headless(Shell("> "), ["ls a"], out.append)
        self.assertEqual(out[0], "> ls a")
        self.assertEqual(out[1], "ls: аргументы: ['a']")

    def test_read_missing(self):
        """Отсутствующий файл сценария."""
        with self.assertRaises(OSError):
            script.read_script("no_such.emu")


if __name__ == "__main__":
    unittest.main()
