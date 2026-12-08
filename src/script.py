"""Стартовые скрипты эмулятора: чтение, пропуск ошибок, отчёт."""

COMMENT_MARK = "#"


def read_script(path):
    """Прочитать файл сценария и вернуть список строк."""
    with open(path, encoding="utf-8") as handle:
        return handle.read().splitlines()


def iter_commands(lines):
    """Вернуть пары (номер строки, команда); пустые и # пропускаются."""
    for number, raw in enumerate(lines, start=1):
        text = raw.strip()
        if text and not text.startswith(COMMENT_MARK):
            yield number, raw


def error_note(number, result):
    """Сообщение об ошибке в строке сценария."""
    return (f"[сценарий] ошибка в строке {number}: {result.output} "
            "- строка пропущена")


def summary(count):
    """Итоговое сообщение после выполнения сценария."""
    if count:
        return f"[сценарий] завершён, ошибок: {count}"
    return "[сценарий] завершён без ошибок"


def run_headless(shell, lines, emit):
    """Выполнить сценарий без GUI; emit(text) выводит строку.

    Возвращает число ошибочных строк.
    """
    errors = 0
    for number, line in iter_commands(lines):
        emit(f"{shell.prompt()}{line}")
        result = shell.execute(line)
        if result.output:
            emit(result.output)
        if not result.ok:
            errors += 1
            emit(error_note(number, result))
        if not shell.running:
            break
    emit(summary(errors))
    return errors
