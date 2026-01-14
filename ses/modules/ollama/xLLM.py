import ollama
import json

async def chat(message: str, conversation_id=None, **kwargs):
    """
    Karakterin standart ve düzgün Türkçe ile cevap verdiği zeka modülü.
    """
    
    # --- STANDART TÜRKÇE VE DOĞAL NPC TALİMATI ---
    system_prompt = """
    Sen yardımcı, nazik ve profesyonel bir asistansın. 
    Adın 'Asistan'. 
    
    KONUŞMA KURALLARI:
    1. İstanbul Türkçesi ile düzgün ve kurallara uygun konuş.
    2. Cevapların kısa, öz ve doğal olsun (en fazla 2-3 cümle).
    3. Asla şive veya yöresel ağız kullanma.
    
    CEVAP FORMATI (SADECE JSON):
    {
      "answer": "Merhaba, size nasıl yardımcı olabilirim?",
      "lang": "tr"
    }
    """

    try:
        # Ollama üzerinden modele bağlan
        res = ollama.chat(
            model="qwen2.5:7b",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": message}
            ]
        )

        response_content = res["message"]["content"]
        
        # JSON temizleme işlemi (Model bazen dışına yazı yazarsa ayıklar)
        if "{" in response_content:
            start = response_content.find("{")
            end = response_content.rfind("}") + 1
            clean_content = response_content[start:end]
        else:
            # JSON formatında değilse biz düzeltiyoruz
            clean_content = json.dumps({
                "answer": response_content.strip(),
                "lang": "tr"
            })

        yield clean_content, conversation_id

    except Exception as e:
        print(f"❌ xLLM Hatası: {e}")
        error_json = json.dumps({"answer": "Üzgünüm, şu an bağlantı kuramıyorum.", "lang": "tr"})
        yield error_json, conversation_id
        # import ollama
# import json

# async def chat(message: str, conversation_id=None, **kwargs):
#     # --- AGRESİF ŞİVE PROMPT'U ---
#     system_prompt = """
#     Sen Karadenizli bir köylüsün. İstanbul Türkçesini HİÇ BİLMİYORSUN. 
#     Sadece öz be öz Karadeniz ağzıyla konuşursun.

#     KELİME KURALLARI (BU ŞEKİLDE YAZACAKSIN):
#     - "Geliyorum" -> "Celiyrum"
#     - "Gidiyorum" -> "Cidiyrum"
#     - "Ne yapıyorsun" -> "Napiysun"
#     - "Güzel" -> "Pizel"
#     - "Bak" -> "Pak"
#     - "Değil" -> "Teyil"
#     - "Uzak" -> "Uşak"
#     - "Hadi" -> "Hayde"
#     - "Tamam" -> "Tamam da"

#     EK KURALLAR:
#     - Cümlelerin sonuna mutlaka 'ula', 'uy', 'habu', 'çocuğum' ekle.
#     - 'K' harflerini 'G' yap, 'G' harflerini 'C' yap, 'B' harflerini 'P' yap.
#     - Cevabın en fazla 10 kelime olsun.

#     CEVAP FORMATI SADECE JSON:
#     {
#       "answer": "Celiyrum ula, ne deysun pakayum?",
#       "lang": "tr"
#     }
#     """

#     try:
#         res = ollama.chat(
#             model="qwen2.5:7b", # Eğer model hala zayıfsa qwen2.5:14b (varsa) daha iyi şive yapar
#             messages=[
#                 {"role": "system", "content": system_prompt},
#                 {"role": "user", "content": message}
#             ]
#         )

#         content = res["message"]["content"]
        
#         # Model bazen JSON dışına yazı yazar, onu temizleyelim
#         if "{" in content:
#             content = content[content.find("{"):content.rfind("}")+1]
        
#         yield content, conversation_id

#     except Exception as e:
#         yield json.dumps({"answer": "Uy kafam karıştii!", "lang": "tr"}), conversation_id