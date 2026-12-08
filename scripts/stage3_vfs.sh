#!/bin/sh
# Проверка работы с разными VFS (этап 3).
# Запуск: scripts/stage3_vfs.sh [--headless]
cd "$(dirname "$0")/.." || exit 1
EXTRA="$*"
PY=${PYTHON:-python3}

for name in minimal several deep; do
    echo "== VFS: $name"
    $PY src/main.py --vfs "examples/vfs/$name.json" --prompt "$name> " \
        --script scripts/test_all.emu $EXTRA
done

for name in bad_json bad_node bad_root bad_base64 no_such_file; do
    echo "== ошибка загрузки: $name"
    $PY src/main.py --vfs "examples/vfs/$name.json" --script scripts/test_all.emu \
        $EXTRA || echo "код возврата: $?"
done
