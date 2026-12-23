# 🧭 SiberPusula: Dijital İzini Bil

**İnsanların dijital güvenlik davranışlarından siber risk düzeyinin tahmini**

SiberPusula, bir kişinin günlük dijital alışkanlıklarına bakarak siber risk düzeyini tahmin eden, makine öğrenmesi tabanlı bir web uygulamasıdır. Kullanıcı kısa bir anketi doldurur. Model anında risk olasılığını hesaplar, sonucu hangi cevapların etkilediğini gösterir ve kişiye özel güvenlik önerileri sunar.

🔗 **Canlı site:** [site adresi].streamlit.app

---

## 👥 Ekip

| Ad | Görev |
|---|---|
| Nurhan Yılmaz | Model entegrasyonu, web sitesi, yayına alma |
| Duygu Baysu | [görev] |
| Nehir Algan | [görev] |

**Ders:** [Ders adı] · **Dönem:** 2026 Güz

---

## 🎯 Problem

Siber saldırıların büyük kısmı teknik açıklardan değil, insan davranışlarından başlar: oltalama e-postaları, sahte acil mesajlar, internette herkese açık kişisel bilgiler. Çoğu kişi kendi alışkanlıklarının ne kadar risk taşıdığını bilmez.

**Araştırma sorusu:** Bir kişinin dijital davranışlarından siber riski önceden tahmin edilebilir mi?

---

## 📊 Veri Seti

- **Kaynak:** PRISM-SE anketi (sosyal mühendisliğe yatkınlığı ölçen bilimsel bir anket)
- **Katılımcı:** 1.294 kişi (Fransa veri seti)
- **Kullanılan soru sayısı:** 35 sorudan seçilen **15 davranış sorusu**

| Soru grubu | Örnek |
|---|---|
| Kişisel bilgi görünürlüğü | Soyadı, telefon ve adresin internette görünmesi |
| Teknik alışkanlıklar | Güvenlik güncellemeleri, yönetici yetkisi kullanımı |
| Davranış ve psikoloji | Acil taleplerde doğrulama, özel tekliflere ilgi |
| Deneyim ve çevre | Kurumdaki rol, kurumun büyüklüğü |

**"Riskli" tanımı:** Sosyal mühendisliğe açıklığı ölçen 4 sorunun toplam puanı (0–16) **7 veya üstüyse** kişi riskli sayılır. Veri setindeki kişilerin **%36,9**'u (478 kişi) bu gruptadır. Bu 4 soru modele girdi olarak **verilmez**, sadece modelin doğruluğunu ölçmek için kullanılır.

---

## 🤖 Model

- **Yöntem:** Lojistik regresyon (scikit-learn)
- **Ön işleme:** Sıralı cevaplar 0–4 arası puanla kodlandı, sırası olmayan sorular one-hot kodlandı, ardından değerler standartlaştırıldı.
- **Neden lojistik regresyon?** Sonucu olasılık olarak verir, her sorunun etkisi görülebilir (açıklanabilirlik) ve orta büyüklükteki veride kararlı çalışır.

### Başarı (10 katlı çapraz doğrulama)

| Ölçüt | Değer | Anlamı |
|---|---|---|
| **AUC** | **0,858** | Riskli ve risksiz kişiyi %85,8 olasılıkla doğru ayırt ediyor |
| Brier skoru | 0,147 | Olasılık tahminlerinin hatası (düşük olması iyi) |
| ECE | 0,02 | Verilen yüzdeler gerçekçi (iyi kalibre) |

Karşılaştırma: Makaledeki 31 soruluk model AUC 0,873. Soru sayısını yarıya indirerek neredeyse aynı başarı elde edildi.

---

## 🌐 Web Sitesi Özellikleri

- **Herkes için:** Öğrenci, çalışan, emekli... Seçilen duruma göre soruların ifadesi değişir.
- **3–4 dakikalık anket:** 15 soru ve 4 araştırma sorusu
- **Anında sonuç:** Risk olasılığı, yüzdelik konum ve risk düzeyi (Düşük / Orta / Yüksek)
- **Açıklanabilir sonuç:** Riski artıran ve azaltan cevapların grafiği
- **Kişiye özel öneriler:** Cevaplara göre güvenlik tavsiyeleri
- **Türkiye verisiyle doğrulama:** Toplanan cevaplarla modelin Türkiye'deki başarısı ölçülür

### Gizlilik
- Ad, e-posta ve IP adresi **kaydedilmez**.
- Cevaplar sadece kullanıcı **onay verirse** kaydedilir.
- Kayıtları sadece proje ekibi şifreli yönetici paneli üzerinden görebilir.
- Sonuç bir teşhis değil, davranışa dayalı bir tahmindir.

---

## 🛠️ Kullanılan Teknolojiler

| Teknoloji | Kullanım |
|---|---|
| Python 3.12 | Programlama dili |
| Streamlit | Web arayüzü |
| scikit-learn | Makine öğrenmesi modeli |
| pandas, NumPy | Veri işleme |
| SQLAlchemy | Veritabanı bağlantısı |
| Supabase (PostgreSQL) | Bulut veritabanı |
| Streamlit Community Cloud | Sitenin yayınlanması |

---

## 📁 Dosya Yapısı

```
siberpusula/
├── app.py                  # Web arayüzü ve yönetici paneli
├── core.py                 # Sorular, model ve öneri kuralları
├── db.py                   # Veritabanı katmanı
├── tasarim.py              # Görsel tasarım (renkler, logo, hareketli arka plan)
├── model/
│   └── risk_model_v2.joblib  # Eğitilmiş model
├── requirements.txt        # Gerekli Python paketleri
└── .streamlit/
    ├── config.toml         # Tema ayarları
    └── secrets.toml.example  # Şifre dosyası örneği
```

---

## 💻 Bilgisayarda Çalıştırma

```bash
pip install -r requirements.txt
streamlit run app.py
```

Windows'ta:
```powershell
py -m pip install -r requirements.txt
py -m streamlit run app.py
```

Site `http://localhost:8501` adresinde açılır. Bilgisayarda çalıştırıldığında cevaplar yerel `data/siberpusula.db` dosyasına kaydedilir. Bulut veritabanı için `.streamlit/secrets.toml` dosyasına `DATABASE_URL` eklenir.

> ⚠️ `secrets.toml` dosyası şifre içerdiği için GitHub'a **yüklenmez**.

---

## 📚 Kaynaklar

Kaynakların tam listesi: [docs/kaynaklar.md](docs/kaynaklar.md)
