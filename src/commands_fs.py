"""Команды работы с файловой системой: ls, cd, tree."""

from commands_common import (
    CommandError, require_dir, resolve, split_options,
)
from commands_common import REASONS
from vfs import PathError, remove_dir, Directory

LS_TEMPLATE = "ls: cannot access '{path}': {reason}"
CD_TEMPLATE = "cd: {path}: {reason}"
TREE_TEMPLATE = "tree: '{path}': {reason}"
RMDIR_TEMPLATE = "rmdir: failed to remove '{path}': {reason}"
ROOT = "/"
PREVIOUS = "-"
MAX_CD_ARGS = 1
ONE = 1
BRANCH = "├── "
LAST = "└── "
PIPE = "│   "
BLANK = "    "
HIDDEN_PREFIX = "."


def visible_names(directory, show_all):
    """Отсортированные имена каталога (скрытые — только при -a)."""
    names = [n for n in directory.children
             if show_all or not n.startswith(HIDDEN_PREFIX)]
    return sorted(names, key=str.lower)


def long_format(name, node):
    """Строка ls -l: тип, права, размер, имя."""
    is_dir = isinstance(node, Directory)
    size = 0 if is_dir else node.size
    kind = "d" if is_dir else "-"
    return f"{kind}rwxr-xr-x {size:>8} {name}"


def ls_block(path, node, flags, header):
    """Текст вывода ls для одного пути."""
    long = "l" in flags
    if not isinstance(node, Directory):
        return long_format(path, node) if long else path
    entries = [(n, node.children[n]) for n in
               visible_names(node, "a" in flags)]
    if "a" in flags:
        entries = [(".", node), ("..", node)] + entries
    lines = [long_format(n, c) if long else n for n, c in entries]
    body = "\n".join(lines) if long else "  ".join(lines)
    return f"{path}:\n{body}" if header else body


def cmd_ls(shell, args):
    """ls [-l] [-a] [путь...]: содержимое каталогов."""
    flags, paths = split_options(args, "la", "ls")
    paths = paths or ["."]
    blocks, errors = [], []
    for path in paths:
        try:
            _, node = resolve(shell, path, LS_TEMPLATE)
        except CommandError as err:
            errors.append(str(err))
            continue
        header = len(paths) > ONE
        blocks.append(ls_block(path, node, flags, header))
    text = "\n".join(errors + ["\n\n".join(b for b in blocks if b)])
    return text.strip("\n"), not errors


def cmd_cd(shell, args):
    """cd [путь]: сменить каталог; без аргумента — корень, '-' — прошлый."""
    if len(args) > MAX_CD_ARGS:
        raise CommandError("cd: too many arguments")
    target = args[0] if args else ROOT
    echo = target == PREVIOUS
    if echo:
        if shell.oldpwd is None:
            raise CommandError("cd: OLDPWD not set")
        target = shell.cwd_text(shell.oldpwd)
    parts, node = resolve(shell, target, CD_TEMPLATE)
    require_dir(node, target, CD_TEMPLATE)
    shell.oldpwd, shell.cwd = shell.cwd, parts
    return (shell.cwd_text() if echo else ""), True


def plural(count, one, many):
    """'1 directory' / '2 directories'."""
    return f"{count} {one if count == ONE else many}"


def tree_children(directory, prefix, show_all):
    """Элементы стека для детей каталога (в обратном порядке)."""
    names = visible_names(directory, show_all)
    items = []
    for index, name in enumerate(names):
        last = index == len(names) - 1
        items.append((name, directory.children[name], prefix, last))
    return items[::-1]


def tree_body(root, show_all):
    """Строки дерева и счётчики (каталоги, файлы) — без рекурсии."""
    lines, dirs, files = [], 0, 0
    stack = tree_children(root, "", show_all)
    while stack:
        name, node, prefix, last = stack.pop()
        lines.append(prefix + (LAST if last else BRANCH) + name)
        if isinstance(node, Directory):
            dirs += 1
            child_prefix = prefix + (BLANK if last else PIPE)
            stack.extend(tree_children(node, child_prefix, show_all))
        else:
            files += 1
    return lines, dirs, files


def cmd_tree(shell, args):
    """tree [-a] [путь]: дерево каталогов и файлов."""
    flags, paths = split_options(args, "a", "tree")
    if len(paths) > ONE:
        raise CommandError("tree: too many arguments")
    path = paths[0] if paths else "."
    _, node = resolve(shell, path, TREE_TEMPLATE)
    require_dir(node, path, TREE_TEMPLATE)
    lines, dirs, files = tree_body(node, "a" in flags)
    summary = (f"{plural(dirs, 'directory', 'directories')}, "
               f"{plural(files, 'file', 'files')}")
    return "\n".join([path] + lines + ["", summary]), True


def is_busy(shell, parts):
    """Корень, текущий каталог и его предки удалять нельзя."""
    return not parts or shell.cwd[:len(parts)] == parts


def remove_path(shell, parts, text):
    """Удалить один каталог по абсолютному пути parts."""
    if is_busy(shell, parts):
        raise CommandError(
            RMDIR_TEMPLATE.format(path=text, reason=REASONS["busy"]))
    try:
        remove_dir(shell.vfs, parts)
    except PathError as err:
        raise CommandError(RMDIR_TEMPLATE.format(
            path=text, reason=REASONS[err.kind])) from None


def rmdir_one(shell, path, with_parents):
    """Удалить каталог path; при -p — и опустевших родителей."""
    parts, _ = resolve(shell, path, RMDIR_TEMPLATE)
    remove_path(shell, parts, path)
    while with_parents and len(parts) > ONE:
        parts = parts[:-1]
        remove_path(shell, parts, "/" + "/".join(parts))


def cmd_rmdir(shell, args):
    """rmdir [-p] каталог...: удалить пустые каталоги (только в памяти)."""
    flags, paths = split_options(args, "p", "rmdir")
    if not paths:
        raise CommandError("rmdir: missing operand")
    errors = []
    for path in paths:
        try:
            rmdir_one(shell, path, "p" in flags)
        except CommandError as err:
            errors.append(str(err))
    return "\n".join(errors), not errors
