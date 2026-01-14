//using System;
//using System.Text;
//using UnityEngine;
//using NativeWebSocket;

//public class WSVoiceClient : MonoBehaviour
//{
//    private WebSocket webSocket;

//    // Karakter üzerindeki AudioSource
//    public AudioSource characterAudio;

//    private bool greeted = false;

//    private async void Start()
//    {
//        // 🔹 AudioSource yoksa otomatik ekle
//        if (characterAudio == null)
//        {
//            characterAudio = gameObject.GetComponent<AudioSource>();
//            if (characterAudio == null)
//                characterAudio = gameObject.AddComponent<AudioSource>();

//            characterAudio.playOnAwake = false;
//            characterAudio.spatialBlend = 1f; // 3D ses
//            characterAudio.volume = 1f;
//        }

//        webSocket = new WebSocket("ws://localhost:8765");

//        webSocket.OnOpen += () =>
//        {
//            Debug.Log("✅ WebSocket bağlandı!");

//            // 🔥 Play'e basınca 1 kere konuşsun
//            if (!greeted)
//            {
//                greeted = true;
//                SendText("Merhaba, ben hazırım");
//            }
//        };

//        webSocket.OnError += (e) =>
//        {
//            Debug.LogError("❌ WebSocket Hata: " + e);
//        };

//        webSocket.OnClose += (e) =>
//        {
//            Debug.Log("🔌 WebSocket kapandı: " + e);
//        };

//        webSocket.OnMessage += (bytes) =>
//        {
//            string message = Encoding.UTF8.GetString(bytes);
//            Debug.Log("📩 Gelen mesaj: " + message);

//            try
//            {
//                ServerResponse json = JsonUtility.FromJson<ServerResponse>(message);

//                if (json != null && !string.IsNullOrEmpty(json.answer))
//                {
//                    // 🔊 Base64 → WAV → AudioClip
//                    byte[] wavBytes = Convert.FromBase64String(json.answer);
//                    AudioClip clip = WAV.ToAudioClip(wavBytes);

//                    if (clip != null)
//                    {
//                        characterAudio.Stop();
//                        characterAudio.clip = clip;
//                        characterAudio.Play();
//                    }
//                    else
//                    {
//                        Debug.LogError("❌ AudioClip oluşturulamadı");
//                    }
//                }
//            }
//            catch (Exception ex)
//            {
//                Debug.LogError("❌ JSON parse hatası: " + ex.Message);
//            }
//        };

//        await webSocket.Connect();
//    }

//    private void Update()
//    {
//#if !UNITY_WEBGL || UNITY_EDITOR
//        webSocket?.DispatchMessageQueue();
//#endif
//    }

//    // 🔹 UI Button / Koddan çağırmak için
//    public async void SendText(string text)
//    {
//        if (webSocket != null && webSocket.State == WebSocketState.Open)
//        {
//            ClientMessage msg = new ClientMessage { text = text };
//            string json = JsonUtility.ToJson(msg);

//            await webSocket.SendText(json);
//            Debug.Log("📤 Gönderildi: " + json);
//        }
//        else
//        {
//            Debug.LogWarning("⚠ WebSocket açık değil");
//        }
//    }

//    [Serializable]
//    public class ClientMessage
//    {
//        public string text;
//    }

//    [Serializable]
//    public class ServerResponse
//    {
//        public string answer;   // Base64 WAV
//        public float duration;
//    }

//    private async void OnApplicationQuit()
//    {
//        if (webSocket != null)
//            await webSocket.Close();
//    }
//}
