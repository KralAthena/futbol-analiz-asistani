# Yerel AI (Ollama) ile güçlü cevaplar

API anahtarı olmadan, kendi bilgisayarında çalışan bir modelle asistan daha esnek cevaplar verebilir.

## Kurulum

1. **Ollama'yı indir ve kur**: https://ollama.com  
2. **Bir model indir** (terminalde):
   ```bash
   ollama run llama3.2
   ```
   İstersen daha büyük modeller: `ollama run mistral`, `ollama run qwen2.5`  
3. **.env dosyana ekle** (proje kökünde):
   ```env
   ollama_base_url=http://localhost:11434
   ollama_model=llama3.2
   ```
4. Backend'i yeniden başlat.

## Nasıl çalışır

- Kurallarla eşleşen sorular (en golcü lig, takım sıralaması vb.) yine anında kural tabanlı cevaplanır.
- **Anlaşılmayan** sorularda uygulama, veritabanındaki lig ve takım istatistiklerini toplar ve bunları Ollama'ya gönderir; model sadece bu veriye dayanarak Türkçe cevap üretir.
- Ollama kapalıysa veya `.env`'de `ollama_base_url` yoksa davranış eskisi gibi kalır (sadece kural tabanlı + fallback mesajı).

## Önerilen modeller (güçlü PC)

- **llama3.2** – Dengeli, hızlı (varsayılan)
- **qwen2.5** – İyi Türkçe, biraz daha ağır
- **mistral** – Hızlı ve kaliteli
