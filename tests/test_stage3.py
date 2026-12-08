"""Тесты этапа 3: загрузка VFS из JSON."""

import json
import os
import sys
import tempfile
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))

from shell import Shell  # noqa: E402
from vfs import Directory, VfsError, load_vfs  # noqa: E402

VFS_DIR = os.path.join(ROOT, "examples", "vfs")


def example(name):
    """Путь к примеру VFS."""
    return os.path.join(VFS_DIR, name + ".json")


def load_text(text):
    """Загрузить VFS из строки JSON через временный файл."""
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "v.json")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text)
        return load_vfs(path)


class LoadTest(unittest.TestCase):
    """Корректные и некорректные VFS."""

    def test_minimal(self):
        """Минимальная VFS — пустой корень."""
        vfs = load_vfs(example("minimal"))
        self.assertEqual(vfs.stats(), (0, 0, 0))

    def test_several(self):
        """Несколько файлов, включая base64."""
        vfs = load_vfs(example("several"))
        self.assertEqual(vfs.stats()[:2], (2, 4))
        self.assertEqual(vfs.root.children["logo.bin"].data[:4], b"\x89PNG")

    def test_deep(self):
        """Не менее трёх уровней вложенности."""
        vfs = load_vfs(example("deep"))
        node = vfs.root
        for name in ("home", "user", "projects", "app", "src"):
            node = node.children[name]
        self.assertIsInstance(node, Directory)

    def test_errors(self):
        """Ошибки: нет файла, плохой JSON, плохая структура."""
        for name in ("bad_json", "bad_node", "bad_root", "bad_base64",
                     "no_such_file"):
            with self.subTest(name=name):
                with self.assertRaises(VfsError):
                    load_vfs(example(name))

    def test_names_and_types(self):
        """Недопустимые имена и типы."""
        bad = [
            {"type": "dir", "children": {"a/b": {"type": "dir"}}},
            {"type": "dir", "children": {"..": {"type": "dir"}}},
            {"type": "dir", "children": []},
            {"type": "dir", "children": {"f": {"type": "file",
                                               "content": 5}}},
            {"type": "dir", "children": {"f": {"type": "file",
                                               "encoding": "latin"}}},
            [],
        ]
        for data in bad:
            with self.subTest(data=data):
                with self.assertRaises(VfsError):
                    load_text(json.dumps(data))


class InfoTest(unittest.TestCase):
    """Служебная команда vfs-info."""

    def test_info(self):
        """Выводит источник и статистику."""
        shell = Shell("> ", load_vfs(example("several")))
        out = shell.execute("vfs-info").output
        self.assertIn("several.json", out)
        self.assertIn("файлов: 4", out)

    def test_default(self):
        """Без --vfs используется пустая VFS."""
        self.assertIn("пустая", Shell().execute("vfs-info").output)


if __name__ == "__main__":
    unittest.main()
