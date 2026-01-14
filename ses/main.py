import asyncio
import json
from modules.ollama import xLLM, xSTT, xTTS


async def mic_chat():
    conversation_id = None
    print("🎧 Voice chat started (qwen2.5:7b)")

    while True:
        # 🎤 Speech to Text
        user_input = xSTT.recognize_speech_from_mic()
        if not user_input:
            continue

        json_buffer = ""
        spoken = False

        # 🤖 LLM (STREAMING AÇIK)
        async for chunk, conversation_id in xLLM.chat(
            message=user_input,
            conversation_id=conversation_id
        ):
            if spoken:
                continue

            chunk = chunk.strip()
            if not chunk:
                continue

            # 🔹 JSON'u biriktir
            json_buffer += chunk

            # 🔹 JSON tamamlanmadıysa deneme
            try:
                data = json.loads(json_buffer)
            except json.JSONDecodeError:
                continue

            # ✅ JSON TAMAM → SADECE CEVAP
            answer = data.get("answer", "").strip()
            lang = data.get("lang", "tr")

            if not answer:
                continue

            print("🤖 Assistant:", answer)

            # 🔊 SADECE answer okunur
            await xTTS.speak(
                text=answer,
                lang=lang
            )

            spoken = True
            json_buffer = ""


if __name__ == "__main__":
    try:
        asyncio.run(mic_chat())
    except KeyboardInterrupt:
        print("\n👋 Voice chat stopped")
