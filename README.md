# SiberPusula (Streamlit)
```
pip install -r requirements.txt
streamlit run app.py
```
Windows: `py -m pip install -r requirements.txt` ve `py -m streamlit run app.py`

## Dosyalar
- `app.py`: arayüz (profil seçimi → 15 soru → değerlendirme → sonuç), "Kayıtlar" yönetici sekmesi
- `core.py`: soru tanımları (TR→FR eşleme), profile göre uyarlanan soru metinleri, model, öneri kuralları
- `db.py`: veritabanı katmanı (SQLAlchemy) — tablo ilk çalıştırmada otomatik oluşur
- `model/risk_model_v2.joblib`: model (pipeline + sütunlar + referans skor dağılımı + metrikler)
- scikit-learn sürümü pickle'ın eğitildiği sürümle (1.9.1) uyumlu olmalı.

## Veritabanı
- Varsayılan: `data/siberpusula.db` (SQLite). Kurulum gerekmez.
- Yanıt yalnızca kullanıcı onay kutusunu işaretlerse kaydedilir. Ad, e-posta, IP tutulmaz.
- Kayıtları görmek için `.streamlit/secrets.toml.example` dosyasını `secrets.toml` olarak kopyalayıp
  `ADMIN_PASSWORD` belirleyin; "Kayıtlar" sekmesinde tablo, grafikler ve CSV indirme bulunur.
- Streamlit Community Cloud'da yerel dosyalar yeniden başlatmada silinir. Orada kalıcı kayıt için
  `DATABASE_URL` ile PostgreSQL (Supabase, Neon vb.) bağlayın ve `psycopg2-binary` kurun.

## Tablo: `responses`
id, created_at, profil, cinsiyet, yas_grubu, egitim, facteur_1 … facteur_26 (orijinal PRISM-SE değerleri),
olasilik, yuzdelik, risk_duzeyi, model_surumu
