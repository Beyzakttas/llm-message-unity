import speech_recognition as sr
import io
import sounddevice as sd
import numpy as np

# --- UNITY İÇİN GEREKLİ OLAN FONKSİYON ---
def recognize_speech_from_bytes(wav_bytes):
    r = sr.Recognizer()
    try:
        # Unity'den gelen baytları sanal bir dosya (BytesIO) gibi okuyoruz
        audio_file = io.BytesIO(wav_bytes)
        with sr.AudioFile(audio_file) as source:
            audio = r.record(source)
        
        # Google STT ile metne çevir
        text = r.recognize_google(audio, language="tr-TR")
        return text
    except sr.UnknownValueError:
        return ""
    except Exception as e:
        print(f"❌ STT Hatası (Bytes): {e}")
        return ""

# --- TERMİNALDEN TEST ETMEK İSTERSEN DİYE (OPSİYONEL) ---
def recognize_speech_from_mic():
    r = sr.Recognizer()
    fs = 16000
    duration = 5
    MIC_DEVICE_INDEX = 1 

    print("🎤 Konuş...")
    recording = sd.rec(int(duration * fs), samplerate=fs, channels=1, dtype='int16', device=MIC_DEVICE_INDEX)
    sd.wait()

    audio_data = sr.AudioData(recording.tobytes(), fs, 2)

    try:
        text = r.recognize_google(audio_data, language="tr-TR")
        print("👤 User:", text)
        return text
    except:
        return ""