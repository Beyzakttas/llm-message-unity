import base64
import json
import uvicorn
import os
from fastapi import FastAPI
from pydantic import BaseModel
from pydub import AudioSegment

# Kendi modüllerini içe aktar
from modules.ollama import xLLM, xSTT, xTTS 

# FFmpeg yollarını ayarla (Dosyalar server.py ile aynı klasörde)
curr_path = os.getcwd()
AudioSegment.converter = os.path.join(curr_path, "ffmpeg.exe")
AudioSegment.ffprobe = os.path.join(curr_path, "ffprobe.exe")

app = FastAPI()

class TalkRequest(BaseModel):
    audio_b64: str

@app.post("/talk")
async def talk(req: TalkRequest):
    try:
        # 1. Unity'den gelen sesi çöz
        wav_bytes = base64.b64decode(req.audio_b64)

        # 2. STT: Sesi metne çevir
        user_text = xSTT.recognize_speech_from_bytes(wav_bytes)
        print(f"👤 Kullanıcı: {user_text}")

        if not user_text or user_text.strip() == "":
            return {"answer": "", "error": "Ses algılanamadı"}

        # 3. LLM: NPC cevabı üret
        full_response = ""
        async for chunk, _ in xLLM.chat(message=user_text):
            full_response += chunk
        
        # --- JSON AYIKLAMA (Parantezleri okumaması için) ---
        try:
            data = json.loads(full_response)
            clean_answer = data.get("answer", full_response)
        except json.JSONDecodeError:
            clean_answer = full_response

        print(f"🤖 NPC: {clean_answer}")

        # 4. TTS: Temiz metni sese çevir
        wav_response_bytes = await xTTS.speak_bytes(clean_answer)

        # 5. Unity'ye gönder
        return {"answer": base64.b64encode(wav_response_bytes).decode("utf-8")}

    except Exception as e:
        print(f"❌ Hata: {str(e)}")
        return {"answer": "", "error": str(e)}

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)