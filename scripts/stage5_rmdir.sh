#!/bin/sh
# Проверка rmdir (этап 5): удаление только в памяти, файл VFS не меняется.
# Запуск: scripts/stage5_rmdir.sh [--headless]
cd "$(dirname "$0")/.." || exit 1
EXTRA="$*"
PY=${PYTHON:-python3}
FILE=examples/vfs/deep.json

BEFORE=$(cksum < "$FILE")
echo "== rmdir на VFS deep.json"
$PY src/main.py --vfs "$FILE" --prompt "{cwd}\$ " \
    --script scripts/test_all.emu $EXTRA
AFTER=$(cksum < "$FILE")
if [ "$BEFORE" = "$AFTER" ]; then
    echo "== файл VFS не изменился (контрольная сумма: $AFTER)"
else
    echo "== ОШИБКА: файл VFS изменился"
fi
