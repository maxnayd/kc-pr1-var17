#!/bin/sh
# Проверка параметров командной строки (этап 2).
# Запуск: scripts/stage2_params.sh [--headless]
# Без --headless откроются окна; сценарий с exit закрывает окно сам.
cd "$(dirname "$0")/.." || exit 1
EXTRA="$*"
PY=${PYTHON:-python3}

echo "== 1. только приглашение и отладочный вывод"
$PY src/main.py --debug --prompt "emu> " --script scripts/startup_basic.emu $EXTRA

echo "== 2. приглашение с подстановками {user}, {host}, {cwd}"
$PY src/main.py --prompt "[{user}@{host} {cwd}]\$ " \
    --script scripts/startup_basic.emu $EXTRA

echo "== 3. все параметры вместе (vfs пока только выводится)"
$PY src/main.py --debug --vfs /path/to/vfs.json --prompt "# " \
    --script scripts/startup_basic.emu $EXTRA

echo "== 4. ошибка: сценарий не найден"
$PY src/main.py --script scripts/no_such.emu $EXTRA || echo "код возврата: $?"
