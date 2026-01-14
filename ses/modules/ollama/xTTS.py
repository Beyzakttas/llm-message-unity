import asyncio
import os
import tempfile
from gtts import gTTS
from pydub import AudioSegment

# Aynı anda birden fazla ses oluşturulmasını engellemek için kilit
tts_lock = asyncio.Lock()

# FFmpeg yollarını pydub'a tanıtıyoruz
# Not: server.py içinde de tanımlanabilir ancak burada olması garantidir.
curr_path = os.getcwd()
AudioSegment.converter = os.path.join(curr_path, "ffmpeg.exe")
AudioSegment.ffprobe = os.path.join(curr_path, "ffprobe.exe")

async def speak_bytes(text: str, lang: str = "tr") -> bytes:
    """
    Metni sese çevirir ve Unity'ye gönderilmek üzere byte dizisi (WAV) döndürür.
    """
    async with tts_lock:
        if not text or text.strip() == "":
            return b""

        # Geçici dosya yolları oluştur
        mp3_path = tempfile.mktemp(suffix=".mp3")
        wav_path = tempfile.mktemp(suffix=".wav")

        try:
            # 1. Google TTS ile MP3 dosyasını oluştur ve kaydet
            tts = gTTS(text=text, lang=lang)
            tts.save(mp3_path)

            # 2. Pydub kullanarak MP3'ü WAV'a dönüştür
            # Unity için en uyumlu format: Mono, 44100Hz
            audio = AudioSegment.from_mp3(mp3_path)
            audio = audio.set_frame_rate(44100).set_channels(1)
            
            # WAV olarak dışa aktar
            audio.export(wav_path, format="wav")

            # 3. Oluşturulan WAV dosyasını bayt (bytes) olarak oku
            with open(wav_path, "rb") as f:
                wav_bytes = f.read()

            print(f"🔊 TTS Başarılı: '{text[:30]}...' -> {len(wav_bytes)} bayt")
            return wav_bytes

        except Exception as e:
            print(f"❌ xTTS Hatası: {str(e)}")
            return b""

        finally:
            # İşlem bittiğinde geçici dosyaları temizle
            try:
                if os.path.exists(mp3_path):
                    os.remove(mp3_path)
                if os.path.exists(wav_path):
                    os.remove(wav_path)
            except Exception as cleanup_error:
                print(f"⚠️ Geçici dosya silme hatası: {cleanup_error}")

# --- Terminal Testi İçin (İsteğe Bağlı) ---
async def speak(text, lang="tr"):
    """Sesi doğrudan bilgisayarda çalmak için (Unity dışı kullanım)"""
    from playsound import playsound
    wav_data = await speak_bytes(text, lang)
    if wav_data:
        temp_wav = "test_output.wav"
        with open(temp_wav, "wb") as f:
            f.write(wav_data)
        playsound(temp_wav)
        os.remove(temp_wav)