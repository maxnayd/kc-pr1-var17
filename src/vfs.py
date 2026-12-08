"""Виртуальная файловая система в памяти, загружаемая из JSON.

Формат узла:
  {"type": "dir", "children": {"имя": узел, ...}}
  {"type": "file", "content": "текст"}                      (UTF-8)
  {"type": "file", "encoding": "base64", "content": "..."}  (двоичные)
Файл на диске только читается, все изменения происходят в памяти.
"""

import base64
import binascii
import json

TYPE_DIR = "dir"
TYPE_FILE = "file"
ENC_UTF8 = "utf-8"
ENC_BASE64 = "base64"
FORBIDDEN_NAMES = ("", ".", "..")
SEPARATOR = "/"


class VfsError(Exception):
    """Ошибка загрузки или формата VFS."""


class File:
    """Файл VFS: хранит байты."""

    def __init__(self, data):
        """Создать файл с содержимым data (bytes)."""
        self.data = data

    @property
    def size(self):
        """Размер файла в байтах."""
        return len(self.data)


class Directory:
    """Каталог VFS: имя -> узел."""

    def __init__(self, children=None):
        """Создать каталог с дочерними узлами."""
        self.children = children if children is not None else {}


class Vfs:
    """Дерево VFS и сведения об источнике."""

    def __init__(self, root=None, source=None):
        """Создать VFS (по умолчанию пустой корень)."""
        self.root = root if root is not None else Directory()
        self.source = source

    def stats(self):
        """Вернуть (число каталогов без корня, файлов, байт) без рекурсии."""
        dirs = files = total = 0
        stack = [self.root]
        while stack:
            for node in stack.pop().children.values():
                if isinstance(node, Directory):
                    dirs += 1
                    stack.append(node)
                else:
                    files += 1
                    total += node.size
        return dirs, files, total


def parse_file(data, where):
    """Создать File по описанию узла."""
    content = data.get("content", "")
    encoding = data.get("encoding", ENC_UTF8)
    if not isinstance(content, str):
        raise VfsError(f"{where}: content должен быть строкой")
    if encoding == ENC_UTF8:
        return File(content.encode("utf-8"))
    if encoding == ENC_BASE64:
        try:
            return File(base64.b64decode(content, validate=True))
        except (binascii.Error, ValueError):
            raise VfsError(f"{where}: неверный base64") from None
    raise VfsError(f"{where}: неизвестная кодировка '{encoding}'")


def parse_children(data, where):
    """Создать дочерние узлы каталога с проверкой имён."""
    children = data.get("children", {})
    if not isinstance(children, dict):
        raise VfsError(f"{where}: children должен быть объектом")
    result = {}
    for name, child in children.items():
        if name in FORBIDDEN_NAMES or SEPARATOR in name:
            raise VfsError(f"{where}: недопустимое имя '{name}'")
        result[name] = parse_node(child, f"{where.rstrip(SEPARATOR)}/{name}")
    return result


def parse_node(data, where):
    """Преобразовать JSON-объект в File или Directory."""
    if not isinstance(data, dict):
        raise VfsError(f"{where}: узел должен быть объектом")
    kind = data.get("type")
    if kind == TYPE_DIR:
        return Directory(parse_children(data, where))
    if kind == TYPE_FILE:
        return parse_file(data, where)
    raise VfsError(f"{where}: type должен быть 'dir' или 'file'")


def load_vfs(path):
    """Загрузить VFS из JSON-файла; ошибки — VfsError."""
    try:
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
    except FileNotFoundError:
        raise VfsError(f"файл не найден: {path}") from None
    except OSError as err:
        raise VfsError(f"не удалось прочитать {path}: {err}") from None
    except ValueError as err:
        raise VfsError(f"неверный формат JSON: {err}") from None
    root = parse_node(data, SEPARATOR)
    if not isinstance(root, Directory):
        raise VfsError("корень VFS должен быть каталогом (type 'dir')")
    return Vfs(root, path)


NOT_FOUND = "noent"
NOT_DIR = "notdir"
NOT_EMPTY = "notempty"


class PathError(VfsError):
    """Путь не найден (kind=noent) или проходит через файл (notdir)."""

    def __init__(self, kind):
        """Запомнить вид ошибки."""
        super().__init__(kind)
        self.kind = kind


def normalize(cwd, path):
    """Вычислить абсолютный путь (кортеж имён) для path относительно cwd."""
    parts = [] if path.startswith(SEPARATOR) else list(cwd)
    for name in path.split(SEPARATOR):
        if name == "..":
            if parts:
                parts.pop()
        elif name not in ("", "."):
            parts.append(name)
    return tuple(parts)


def node_at(vfs, parts):
    """Найти узел по абсолютному пути; ошибки — PathError."""
    node = vfs.root
    for name in parts:
        if not isinstance(node, Directory):
            raise PathError(NOT_DIR)
        if name not in node.children:
            raise PathError(NOT_FOUND)
        node = node.children[name]
    return node


def remove_dir(vfs, parts):
    """Удалить пустой каталог (только в памяти); ошибки — PathError."""
    node = node_at(vfs, parts)
    if not isinstance(node, Directory):
        raise PathError(NOT_DIR)
    if node.children:
        raise PathError(NOT_EMPTY)
    del node_at(vfs, parts[:-1]).children[parts[-1]]
