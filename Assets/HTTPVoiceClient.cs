using System;
using System.Collections;
using System.Text;
using UnityEngine;
using UnityEngine.Networking;

[Serializable]
public class TalkRequest { public string audio_b64; }

[Serializable]
public class TalkResponse { public string answer; }

public class HTTPVoiceClient : MonoBehaviour
{
    public AudioSource characterAudio;
    private bool isTalking = false;
    private int sampleRate = 16000;
    private string url = "http://127.0.0.1:8000/talk";

    private void Start()
    {
        if (characterAudio == null) characterAudio = gameObject.AddComponent<AudioSource>();
    }

    private void Update()
    {
        if (Input.GetKeyDown(KeyCode.V) && !isTalking)
        {
            StartCoroutine(RecordAndSendCoroutine());
        }
    }

    private IEnumerator RecordAndSendCoroutine()
    {
        isTalking = true;
        AudioClip micClip = Microphone.Start(null, false, 5, sampleRate);
        Debug.Log("🎤 Kayıt Başladı (5 sn)...");

        yield return new WaitForSeconds(5f);

        Microphone.End(null);
        Debug.Log("🔄 İşleniyor...");

        // Float array al
        float[] samples = new float[micClip.samples * micClip.channels];
        micClip.GetData(samples, 0);

        // WAV Encode (Aşağıdaki yardımcı sınıfı kullanır)
        byte[] wavBytes = AudioWavEncoder.Encode(samples, micClip.frequency, micClip.channels);

        // JSON Hazırlama
        TalkRequest req = new TalkRequest { audio_b64 = Convert.ToBase64String(wavBytes) };
        string jsonPayload = JsonUtility.ToJson(req);

        using (UnityWebRequest www = new UnityWebRequest(url, "POST"))
        {
            byte[] bodyRaw = Encoding.UTF8.GetBytes(jsonPayload);
            www.uploadHandler = new UploadHandlerRaw(bodyRaw);
            www.downloadHandler = new DownloadHandlerBuffer();
            www.SetRequestHeader("Content-Type", "application/json");

            yield return www.SendWebRequest();

            if (www.result == UnityWebRequest.Result.Success)
            {
                TalkResponse resp = JsonUtility.FromJson<TalkResponse>(www.downloadHandler.text);
                if (!string.IsNullOrEmpty(resp.answer))
                {
                    byte[] responseWav = Convert.FromBase64String(resp.answer);
                    AudioClip clip = WAV.ToAudioClip(responseWav, "response");
                    if (clip != null)
                    {
                        characterAudio.clip = clip;
                        characterAudio.Play();
                    }
                }
            }
            else { Debug.LogError("HTTP Hatası: " + www.error); }
        }
        isTalking = false;
    }
}