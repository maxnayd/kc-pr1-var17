"""Тесты этапа 4: ls, cd, tree, cal, history."""

import datetime
import os
import sys
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))

from shell import Shell  # noqa: E402
from vfs import load_vfs  # noqa: E402

TODAY = datetime.date(2026, 12, 8)


def make(name="deep"):
    """Эмулятор с VFS из examples/vfs и фиксированной датой."""
    path = os.path.join(ROOT, "examples", "vfs", name + ".json")
    return Shell("> ", load_vfs(path), today=lambda: TODAY)


class LsTest(unittest.TestCase):
    """Команда ls."""

    def test_root(self):
        """Содержимое корня отсортировано."""
        self.assertEqual(make().execute("ls").output, "etc  home  tmp")

    def test_hidden_and_all(self):
        """Скрытые файлы видны только с -a."""
        shell = make()
        self.assertNotIn(".hidden", shell.execute("ls home/user").output)
        out = shell.execute("ls -a home/user").output
        self.assertTrue(out.startswith(".  ..  .hidden"))

    def test_long(self):
        """-l показывает тип, права и размер."""
        out = make("several").execute("ls -l").output.splitlines()
        self.assertIn("-rwxr-xr-x       19 readme.txt", out)
        self.assertTrue(any(line.endswith("readme.txt") for line in out))
        self.assertTrue(any(line.startswith("d") for line in out))

    def test_file_and_many(self):
        """ls для файла и для нескольких путей."""
        shell = make()
        self.assertEqual(shell.execute("ls etc/hosts").output, "etc/hosts")
        out = shell.execute("ls etc tmp").output
        self.assertIn("etc:\nempty_dir  hosts", out)
        self.assertIn("tmp:", out)

    def test_errors(self):
        """Нет пути, файл в середине пути, неверная опция."""
        shell = make()
        result = shell.execute("ls nope")
        self.assertFalse(result.ok)
        self.assertIn("No such file or directory", result.output)
        self.assertIn("Not a directory", shell.execute("ls etc/hosts/x").output)
        self.assertIn("invalid option", shell.execute("ls -z").output)

    def test_partial_error(self):
        """Ошибка по одному пути не мешает другим."""
        result = make().execute("ls nope etc")
        self.assertFalse(result.ok)
        self.assertIn("empty_dir", result.output)


class CdTest(unittest.TestCase):
    """Команда cd."""

    def test_navigation(self):
        """Абсолютные, относительные пути, .. и ."""
        shell = make()
        shell.execute("cd home/user/projects")
        self.assertEqual(shell.cwd_text(), "/home/user/projects")
        shell.execute("cd ../docs")
        self.assertEqual(shell.cwd_text(), "/home/user/docs")
        shell.execute("cd ./../../..")
        self.assertEqual(shell.cwd_text(), "/")
        shell.execute("cd ../../..")
        self.assertEqual(shell.cwd_text(), "/")

    def test_no_args_and_dash(self):
        """cd без аргументов — корень; cd - — прошлый каталог."""
        shell = make()
        shell.execute("cd /etc")
        shell.execute("cd")
        self.assertEqual(shell.cwd_text(), "/")
        self.assertEqual(shell.execute("cd -").output, "/etc")
        self.assertFalse(make().execute("cd -").ok)

    def test_errors(self):
        """Нет каталога, файл, много аргументов."""
        shell = make()
        for line in ("cd nope", "cd /etc/hosts", "cd a b"):
            with self.subTest(line=line):
                self.assertFalse(shell.execute(line).ok)
        self.assertEqual(shell.cwd_text(), "/")

    def test_prompt_cwd(self):
        """{cwd} в приглашении обновляется."""
        shell = Shell("{cwd}$ ", load_vfs(os.path.join(
            ROOT, "examples", "vfs", "deep.json")))
        shell.execute("cd /etc")
        self.assertEqual(shell.prompt(), "/etc$ ")

    def test_relative_ls(self):
        """ls работает относительно текущего каталога."""
        shell = make()
        shell.execute("cd /home/user")
        self.assertEqual(shell.execute("ls").output, "docs  projects")


class TreeTest(unittest.TestCase):
    """Команда tree."""

    def test_tree(self):
        """Вид дерева и итоговая строка."""
        out = make().execute("tree etc").output
        self.assertEqual(out, "etc\n├── empty_dir\n└── hosts\n\n"
                              "1 directory, 1 file")

    def test_nested_and_hidden(self):
        """Вложенность, скрытые файлы только с -a."""
        shell = make()
        out = shell.execute("tree home/user").output
        self.assertIn("│   └── cv.txt", out)
        self.assertNotIn(".hidden", out)
        self.assertIn(".hidden", shell.execute("tree -a home/user").output)

    def test_empty_root(self):
        """tree пустой VFS."""
        self.assertEqual(make("minimal").execute("tree").output,
                         ".\n\n0 directories, 0 files")

    def test_errors(self):
        """Нет пути, файл, много аргументов."""
        shell = make()
        for line in ("tree nope", "tree etc/hosts", "tree a b"):
            with self.subTest(line=line):
                self.assertFalse(shell.execute(line).ok)


class CalTest(unittest.TestCase):
    """Команда cal."""

    def test_current_month(self):
        """Без аргументов — текущий месяц (дата подменена)."""
        out = make().execute("cal").output.splitlines()
        self.assertEqual(out[0].strip(), "December 2026")
        self.assertEqual(out[1], "Su Mo Tu We Th Fr Sa")
        self.assertEqual(out[2], "       1  2  3  4  5")

    def test_month_year(self):
        """Месяц и год; високосный февраль."""
        out = make().execute("cal 2 2024").output
        self.assertIn("29", out.splitlines()[-1])

    def test_year(self):
        """Один аргумент — год."""
        out = make().execute("cal 2026").output
        self.assertIn("2026", out.splitlines()[0])
        self.assertIn("September", out)

    def test_errors(self):
        """Неверный месяц, год, текст, лишние аргументы."""
        shell = make()
        for line in ("cal 13 2026", "cal 0 2026", "cal 1 0", "cal x",
                     "cal 1 2 3", "cal 1 10000"):
            with self.subTest(line=line):
                self.assertFalse(shell.execute(line).ok)


class HistoryTest(unittest.TestCase):
    """Команда history."""

    def test_history(self):
        """Нумерация и включение самой команды history."""
        shell = make()
        shell.execute("ls")
        shell.execute("cd /etc")
        out = shell.execute("history").output.splitlines()
        self.assertEqual(out, ["    1  ls", "    2  cd /etc",
                               "    3  history"])

    def test_limit_and_clear(self):
        """history N и history -c."""
        shell = make()
        for line in ("ls", "ls", "cd /"):
            shell.execute(line)
        out = shell.execute("history 2").output.splitlines()
        self.assertEqual(out[-1], "    4  history 2")
        self.assertEqual(len(out), 2)
        shell.execute("history -c")
        self.assertEqual(shell.history, [])

    def test_errors(self):
        """Неверные аргументы."""
        shell = make()
        self.assertFalse(shell.execute("history x").ok)
        self.assertFalse(shell.execute("history 1 2").ok)

    def test_failed_commands_recorded(self):
        """Ошибочные строки тоже попадают в историю."""
        shell = make()
        shell.execute("nope")
        self.assertEqual(shell.history, ["nope"])


if __name__ == "__main__":
    unittest.main()
