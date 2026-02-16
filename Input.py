import subprocess
import os
import shlex  # Помогает правильно разбирать пути в кавычках
from StartAIcode import create_ai_tool, WORKSPACE


def extract_file_content(user_input):
    """
    Ищет пути к файлам в сообщении пользователя.
    Если находит — читает файл и возвращает его текст.
    """
    file_content = ""
    found_path = None

    # Пытаемся разбить строку, учитывая кавычки (для путей с пробелами)
    try:
        tokens = shlex.split(user_input, posix=False)
    except:
        tokens = user_input.split()

    for token in tokens:
        # Убираем кавычки, если они остались
        clean_path = token.strip('"').strip("'")

        if os.path.isfile(clean_path):
            found_path = clean_path
            try:
                # Пробуем UTF-8
                with open(clean_path, "r", encoding="utf-8") as f:
                    file_content = f.read()
            except UnicodeDecodeError:
                try:
                    # Если не вышло, пробуем Windows-1251
                    with open(clean_path, "r", encoding="cp1251") as f:
                        file_content = f.read()
                except:
                    print(f"⚠️ Файл найден, но не удалось прочитать кодировку: {clean_path}")
            break  # Берем первый найденный файл

    return found_path, file_content


def main():
    print(f"🚀 OctiAI запущен. Я вижу файлы, которые ты мне даешь!")
    print(f"Папка для инструментов: {WORKSPACE}")

    while True:
        try:
            user_input = input("\n👤 Вы > ").strip()
        except KeyboardInterrupt:
            break

        if not user_input: continue
        if user_input.lower() in ["exit", "выход"]: break

        # 1. ПРОВЕРКА: Есть ли файл в запросе?
        found_path, content = extract_file_content(user_input)

        final_prompt = user_input
        if found_path and content:
            print(f"📖 Читаю файл: {found_path} ... (Загружено {len(content)} символов)")
            # Добавляем код файла прямо в запрос к ИИ
            final_prompt = f"""
            {user_input}

            ВОТ СОДЕРЖИМОЕ ФАЙЛА ({found_path}):
            ```python
            {content}
            ```
            """

        print("🧠 Думаю...")
        result = create_ai_tool(final_prompt)

        if result["type"] == "chat":
            print(f"\n🤖 AI: {result['content']}")

        elif result["type"] == "error":
            print(f"\n⛔ {result['content']}")

        elif result["type"] == "file":
            print(f"\n📝 План: {result['explanation']}")
            script_path = os.path.join(WORKSPACE, result["filename"])

            print(f"⚙️ Выполняю исправление...")
            try:
                process = subprocess.run(
                    ["python", script_path],
                    capture_output=True, text=True, encoding="utf-8"
                )

                print("\n📊 РЕЗУЛЬТАТ:")
                if process.stdout: print(process.stdout)
                if process.stderr: print(f"⚠️ Ошибка скрипта:\n{process.stderr}")

            except Exception as e:
                print(f"⛔ Ошибка запуска: {e}")

            finally:
                if os.path.exists(script_path):
                    os.remove(script_path)
                    print(f"\n🧹 Инструмент удален.")
                print("--- Готово ---")


if __name__ == "__main__":
    main()