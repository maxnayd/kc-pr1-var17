#!/bin/sh
# Проверка команд этапа 4 на разных VFS.
# Запуск: scripts/stage4_commands.sh [--headless]
cd "$(dirname "$0")/.." || exit 1
EXTRA="$*"
PY=${PYTHON:-python3}

for name in minimal several deep; do
    echo "== VFS: $name"
    $PY src/main.py --vfs "examples/vfs/$name.json" --prompt "{cwd}\$ " \
        --script scripts/test_all.emu $EXTRA
done
