import os
import uuid
from google import genai
from Rules import rules_list

WORKSPACE = r"D:\OctiAIfiles"
os.makedirs(WORKSPACE, exist_ok=True)


def get_client():
    # Убедись, что переменная окружения GOOGLE_API_KEY установлена
    return genai.Client()


def create_ai_tool(task_description: str):
    client = get_client()
    rules_text = "\n".join(rules_list)

    prompt = f"{rules_text}\n\nЗАДАЧА: {task_description}"

    try:
        response = client.models.generate_content(
            model="gemini-3-flash-preview",
            contents=prompt
        )
        text = response.text.strip()
    except Exception as e:
        return {"type": "error", "content": f"Ошибка API (создание): {e}"}

    # Обработка простого ответа
    if "===ANSWER===" in text:
        content = text.split("===ANSWER===")[-1].strip()
        return {"type": "chat", "content": content}

    # Обработка кода
    if "===CODE===" in text:
        try:
            parts = text.split("===CODE===")
            explanation = parts[0].replace("===EXPLANATION===", "").strip()
            code = parts[1].strip()

            # Чистка от ```python ... ```
            if code.startswith("```"):
                code = "\n".join(code.split("\n")[1:]) if "\n" in code else code
            if code.endswith("```"):
                code = code[:-3].strip()

            filename = f"tool_{uuid.uuid4().hex[:8]}.py"
            path = os.path.join(WORKSPACE, filename)

            with open(path, "w", encoding="utf-8") as f:
                f.write(code)

            return {"type": "file", "filename": filename, "explanation": explanation}
        except Exception as e:
            return {"type": "error", "content": f"Ошибка парсинга кода: {e}"}

    return {"type": "chat", "content": text}


def analyze_execution(task, logs):
    client = get_client()
    prompt = f"""
    Пользователь просил: "{task}"
    Скрипт выполнился и выдал такие логи:
    ---
    {logs}
    ---
    Задание выполнено? Ответь как человек пользователю, подтверди успех или объясни ошибку, опираясь на логи выше.
    """
    try:
        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=prompt
        )
        return response.text.strip()
    except Exception as e:
        return f"⚠️ Не удалось проанализировать логи: {e}"