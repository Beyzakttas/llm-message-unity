using System;
using UnityEngine;

public static class WAV
{
    public static AudioClip ToAudioClip(byte[] wavFileBytes, string clipName = "wavClip")
    {
        if (wavFileBytes == null || wavFileBytes.Length < 44)
        {
            Debug.LogError("WAV Hatası: Bayt dizisi boş veya 44 baytlık Header'dan kısa!");
            return null;
        }

        try
        {
            // 1. WAV Header Bilgilerini Oku
            int channels = wavFileBytes[22]; // Mono=1, Stereo=2
            int sampleRate = BitConverter.ToInt32(wavFileBytes, 24);

            // "data" chunk'ının yerini bul (Bazen header 44 byte'tan uzun olabilir)
            int pos = 12;
            while (pos < wavFileBytes.Length - 4)
            {
                if (wavFileBytes[pos] == 'd' && wavFileBytes[pos + 1] == 'a' &&
                    wavFileBytes[pos + 2] == 't' && wavFileBytes[pos + 3] == 'a')
                {
                    pos += 4;
                    break;
                }
                pos++;
            }

            int subChunk2Size = BitConverter.ToInt32(wavFileBytes, pos);
            pos += 4; // Verinin başladığı nokta

            // 16-bit PCM olduğu varsayılıyor (gTTS + Pydub çıktısı böyledir)
            int sampleCount = subChunk2Size / 2;
            float[] audioData = new float[sampleCount];

            for (int i = 0; i < sampleCount && pos + 1 < wavFileBytes.Length; i++)
            {
                short sample = BitConverter.ToInt16(wavFileBytes, pos);
                audioData[i] = sample / 32768f; // Float (-1.0f ile 1.0f arası) normalizasyon
                pos += 2;
            }

            // 2. AudioClip Oluştur
            AudioClip audioClip = AudioClip.Create(clipName, sampleCount / channels, channels, sampleRate, false);
            audioClip.SetData(audioData, 0);

            Debug.Log($"✅ Ses Çözüldü: {sampleRate}Hz, {channels} Kanal, Süre: {audioClip.length}s");
            return audioClip;
        }
        catch (Exception e)
        {
            Debug.LogError("WAV Çözme Hatası: " + e.Message);
            return null;
        }
    }
}