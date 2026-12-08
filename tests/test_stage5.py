"""Тесты этапа 5: rmdir (только в памяти)."""

import hashlib
import os
import sys
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))

from shell import Shell  # noqa: E402
from vfs import load_vfs  # noqa: E402

DEEP = os.path.join(ROOT, "examples", "vfs", "deep.json")


def make():
    """Эмулятор с VFS deep.json."""
    return Shell("> ", load_vfs(DEEP))


class RmdirTest(unittest.TestCase):
    """Команда rmdir."""

    def test_remove_empty(self):
        """Пустой каталог удаляется."""
        shell = make()
        self.assertTrue(shell.execute("rmdir tmp").ok)
        self.assertNotIn("tmp", shell.execute("ls").output)

    def test_several(self):
        """Несколько каталогов; ошибка по одному не мешает остальным."""
        shell = make()
        result = shell.execute("rmdir tmp nope etc/empty_dir")
        self.assertFalse(result.ok)
        self.assertIn("nope", result.output)
        self.assertNotIn("tmp", shell.execute("ls").output)
        self.assertEqual(shell.execute("ls etc").output, "hosts")

    def test_errors(self):
        """Непустой, файл, нет пути, корень, без операнда."""
        shell = make()
        cases = {
            "rmdir etc": "Directory not empty",
            "rmdir etc/hosts": "Not a directory",
            "rmdir nope": "No such file or directory",
            "rmdir /": "Device or resource busy",
            "rmdir": "missing operand",
            "rmdir -x tmp": "invalid option",
        }
        for line, text in cases.items():
            with self.subTest(line=line):
                result = shell.execute(line)
                self.assertFalse(result.ok)
                self.assertIn(text, result.output)

    def test_busy_cwd(self):
        """Текущий каталог и его предки удалять нельзя."""
        shell = make()
        shell.execute("cd /home/guest")
        for line in ("rmdir .", "rmdir /home/guest", "rmdir /home", "rmdir .."):
            with self.subTest(line=line):
                self.assertIn("busy", shell.execute(line).output)

    def test_parents(self):
        """-p удаляет опустевших родителей и останавливается."""
        shell = make()
        shell.execute("rmdir -p home/guest")
        self.assertEqual(shell.execute("ls home").output, "user")
        result = shell.execute("rmdir -p home/user/projects/app/src/utils")
        self.assertFalse(result.ok)
        self.assertIn("Directory not empty", result.output)
        self.assertEqual(
            shell.execute("ls home/user/projects/app/src").output, "main.py")

    def test_file_on_disk_unchanged(self):
        """Файл VFS на диске не меняется."""
        with open(DEEP, "rb") as handle:
            before = hashlib.sha256(handle.read()).hexdigest()
        shell = make()
        shell.execute("rmdir tmp")
        with open(DEEP, "rb") as handle:
            after = hashlib.sha256(handle.read()).hexdigest()
        self.assertEqual(before, after)

    def test_reload_restores(self):
        """Новая загрузка снова содержит удалённый каталог."""
        make().execute("rmdir tmp")
        self.assertIn("tmp", make().execute("ls").output)

    def test_tree_after_remove(self):
        """tree отражает удаление."""
        shell = make()
        shell.execute("rmdir home/guest")
        self.assertNotIn("guest", shell.execute("tree home").output)


if __name__ == "__main__":
    unittest.main()
