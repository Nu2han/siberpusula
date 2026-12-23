"""Streamlit'ten bağımsız model mantığı (test edilebilir)."""
from pathlib import Path
import warnings
import joblib
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
MODEL_DIR = Path(__file__).parent / "model"

# key, bölüm, Türkçe soru, [(Türkçe etiket, PRISM-SE anketindeki Fransızca değer), ...]
LIKERT = [("Hiçbir zaman", "Jamais"), ("Nadiren", "Rarement"), ("Bazen", "Parfois"),
          ("Sık sık", "Souvent"), ("Her zaman", "Toujours")]
VISIBLE = [("Hayır, hiçbir yerde", "Jamais"), ("Çok az yerde", "Rarement"), ("Bazı yerlerde", "Parfois"),
           ("Çoğu yerde", "Souvent"), ("Evet, her yerde", "Toujours")]

QUESTIONS = [
    # --- Kişisel bilgilerin görünürlüğü
    ("Facteur_1", "Kişisel bilgi görünürlüğü", "Soyadınız sosyal medya hesaplarınızda herkese açık mı?", VISIBLE),
    ("Facteur_3", "Kişisel bilgi görünürlüğü", "Telefon numaranız internette herkese açık mı? (profil, ilan, web sitesi vb.)", VISIBLE),
    ("Facteur_5", "Kişisel bilgi görünürlüğü", "Ev adresiniz internette bulunabiliyor mu? (konumlu paylaşım, ilan, rehber vb.)", VISIBLE),
    # --- Teknik beceriler
    ("Facteur_8", "Teknik alışkanlıklar", "İşinizde, okulunuzda veya günlük hayatınızda uzmanlık gerektiren yazılımları (Photoshop, AutoCAD, Excel makroları, muhasebe programları vb.) ne sıklıkla kullanıyorsunuz?", LIKERT),
    ("Facteur_9", "Teknik alışkanlıklar", "Bilgisayarınızı ne sıklıkla yönetici (admin) yetkisiyle kullanıyorsunuz? (program kurma, ayar değiştirme vb.)", LIKERT),
    ("Facteur_11", "Teknik alışkanlıklar", "Siber güvenlik eğitimi veya farkındalık programlarına ne sıklıkla katılıyorsunuz?",
        [("Hiçbir zaman", "Jamais"), ("Nadiren (2-3 yılda bir)", "Rarement (une fois tous les 2-3 ans)"),
         ("Bazen (yılda bir)", "Parfois (une fois par an)"), ("Sık sık (yılda birkaç kez)", "Souvent (plusieurs fois par an)"),
         ("Düzenli (sürekli eğitim)", "Régulièrement (formations continues)")]),
    ("Facteur_13", "Teknik alışkanlıklar", "Cihazlarınıza güvenlik güncellemelerini ne sıklıkla yüklüyorsunuz?",
        [("Hiçbir zaman", "Jamais"), ("Nadiren (aylar sonra)", "Rarement (plusieurs mois de retard)"),
         ("Bazen (birkaç hafta sonra)", "Parfois (quelques semaines de retard)"), ("Sık sık (hafta içinde)", "Souvent (dans la semaine)"),
         ("Her zaman (çıkar çıkmaz)", "Toujours (Immédiatement dès leur disponibilité)")]),
    # --- Psikolojik / davranışsal
    ("Facteur_17", "Davranış ve psikoloji", "Size sunulan özel teklifler, beklenmedik ödüller veya gizli bilgiler ilginizi çeker mi?", LIKERT),
    ("Facteur_19", "Davranış ve psikoloji", "Alışılmadık veya acil bir talep geldiğinde harekete geçmeden önce doğrulama yapar mısınız?", LIKERT),
    ("Facteur_20", "Davranış ve psikoloji", "Şu an hayatınızda sizi en çok motive eden şey nedir?",
        [("Para ve finansal güvence", "L'argent et la sécurité financière"), ("Kariyer ve mesleki başarı", "La carrière et la réussite professionnelle"),
         ("Aile ve yakınlar", "La famille et les proches"), ("Güç ve etki", "Le pouvoir et l'influence"),
         ("Bilgi ve öğrenme", "La connaissance et l'information")]),
    ("Facteur_21", "Davranış ve psikoloji", "Tanımadığınız kişilerle (yazışma, telefon veya yüz yüze) iletişim tarzınız nasıldır?",
        [("Çok resmi ve mesafeli", "Très formel et distant"), ("Daha çok resmi", "Plutôt formel"), ("Normal ve tarafsız", "Courant et neutre"),
         ("Daha samimi", "Plutôt familier"), ("Çok samimi ve arkadaşça", "Très familier et amical")]),
    ("Facteur_30", "Davranış ve psikoloji", "Günlük yazışmalarınızda en sık hangi iletişim kanalını kullanıyorsunuz?",
        [("Yalnızca e-posta", "E-mail uniquement"), ("Anlık mesajlaşma (WhatsApp, Teams, Slack…)", "Messagerie instantanée (chat, WhatsApp, Teams, Slack, etc.)"),
         ("Telefon (arama veya SMS)", "Téléphone (appels ou SMS)"), ("Birden fazla kanal eşit", "Plusieurs canaux de manière égale"),
         ("Sosyal medya", "Réseaux sociaux")]),
    # --- Deneyim / bağlam
    ("Facteur_23", "Deneyim ve çevre", "İşinizde, okulunuzda veya gönüllü çalışmalarınızda rolünüz hangisine daha yakın?",
        [("Yeni başlayan / öğrenci / stajyer", "Stagiaire ou débutant"), ("Ekip üyesi / çalışan", "Employé ou technicien"),
         ("Küçük bir ekipten sorumlu", "Cadre intermédiaire ou superviseur"), ("Yönetici / müdür", "Cadre supérieur ou manager"),
         ("Kurumun en üst yöneticisi", "Direction ou cadre dirigeant")]),
    ("Facteur_25", "Deneyim ve çevre", "Gizli veya önemli bilgilerle (kişisel veriler, finans, sözleşmeler, proje dosyaları vb.) ne kadar ilgileniyorsunuz?",
        [("Hiç", "Pas du tout"), ("Az", "Peu impliqué"), ("Orta düzeyde", "Modérément impliqué"),
         ("Çok", "Très impliqué"), ("Bu bilgilerden ben sorumluyum", "Responsable principal")]),
    ("Facteur_26", "Deneyim ve çevre", "Çalıştığınız veya okuduğunuz yer kaç kişilik? (Şu an hiçbiri yoksa en son bulunduğunuz yeri düşünün.)",
        [("10 kişiden az", "Très petite structure (moins de 10 personnes)"), ("10–50 kişi", "Petite entreprise (10 à 50 personnes)"),
         ("50–500 kişi", "Moyenne entreprise (50 à 500 personnes)"), ("500 kişiden fazla", "Grande entreprise (plus de 500 personnes)"),
         ("Çok büyük / stratejik kurum (bakanlık, holding, büyük üniversite vb.)", "Organisation majeure ou stratégique")]),
]


# --- Etiket (hedef) soruları: PRISM-SE'de "riskli" tanımını oluşturan 4 madde (Q15, Q31, Q32, Q33).
# Modele GİRMEZ; yalnızca veritabanına etiket olarak kaydedilir (Türkiye verisiyle dış doğrulama için).
TARGET_QUESTIONS = [
    ("Facteur_15", "İnternette tanıştığınız ya da karşılaştığınız kişilere kolayca güvenir misiniz?", LIKERT),
    ("Facteur_31", "Size gelen acil veya önemli mesajlara genellikle ne kadar hızlı cevap verirsiniz?",
        [("Hızlı değil (saatler / günler sonra)", "Jamais rapidement (plusieurs heures ou jours)"),
         ("Nadiren hızlı", "Rarement rapidement"), ("Bazen hızlı", "Parfois rapidement"),
         ("Çoğunlukla hızlı (bir saat içinde)", "Souvent rapidement (dans l'heure)"),
         ("Hemen (birkaç dakika içinde)", "Immédiatement (dans les minutes)")]),
    ("Facteur_32", "Çok iyi tanımadığınız kişiler sizden yardım istediğinde yardım etmeye istekli olur musunuz?", LIKERT),
    ("Facteur_33", "Çok iyi tanımadığınız kişilerden gelen e-posta eklerini açar veya linklere tıklar mısınız?", LIKERT),
]
PROXY_CUTOFF = 7  # 4 maddenin toplamı (0–16) bu değer veya üstündeyse "riskli" (veri setinde 478/1294 kişi)


def proxy_label(a: dict) -> tuple:
    """4 etiket sorusundan (toplam puan 0–16, etiket 0/1) hesaplar; modelin eğitildiği tanımla aynı."""
    total = 0
    for key, _, opts in TARGET_QUESTIONS:
        total += [fr for _, fr in opts].index(a[key])
    return total, int(total >= PROXY_CUTOFF)


SHORT = {"Facteur_1": "Soyadı görünürlüğü", "Facteur_3": "Telefon görünürlüğü", "Facteur_5": "Ev adresi görünürlüğü",
         "Facteur_8": "Uzman yazılım kullanımı", "Facteur_9": "Yönetici yetkisi", "Facteur_11": "Güvenlik eğitimi",
         "Facteur_13": "Güncelleme alışkanlığı", "Facteur_17": "Teklif/ödül ilgisi", "Facteur_19": "Doğrulama alışkanlığı",
         "Facteur_20": "Motivasyon", "Facteur_21": "İletişim tarzı", "Facteur_30": "İletişim kanalı",
         "Facteur_23": "Görev düzeyi", "Facteur_25": "Hassas proje", "Facteur_26": "Kurum büyüklüğü"}

# Katılımcının durumu: iş/okul bağlamlı soruların metni buna göre uyarlanır.
# Seçenek değerleri (dolayısıyla model girdisi) değişmez; yalnızca soru metni kişiye göre okunur.
PROFILES = ["Öğrenci", "Çalışan (kamu / özel)", "Kendi işim / serbest meslek", "Emekli", "Şu an çalışmıyorum"]

PROFILE_TEXT = {
    "Öğrenci": {
        "Facteur_8": "Derslerinizde, projelerinizde veya işinizde uzmanlık gerektiren yazılımları (MATLAB, AutoCAD, SPSS, Photoshop vb.) ne sıklıkla kullanıyorsunuz?",
        "Facteur_23": "Okulda, kulüplerde, stajda veya işte rolünüz hangisine daha yakın?",
        "Facteur_25": "Okulda, stajda, işte veya gönüllü çalışmalarda gizli ya da önemli bilgilerle (kişisel veriler, proje dosyaları, finans vb.) ne kadar ilgileniyorsunuz?",
        "Facteur_26": "Okuduğunuz ya da çalıştığınız kurum (okul, üniversite, işyeri) kaç kişilik?",
    },
    "Çalışan (kamu / özel)": {
        "Facteur_8": "İşinizde uzmanlık gerektiren yazılımları (Photoshop, AutoCAD, SAP, muhasebe programları vb.) ne sıklıkla kullanıyorsunuz?",
        "Facteur_23": "İşyerindeki rolünüz hangisine daha yakın?",
        "Facteur_25": "İşinizde gizli veya önemli bilgilerle (müşteri verileri, finans, sözleşmeler, stratejik projeler vb.) ne kadar ilgileniyorsunuz?",
        "Facteur_26": "Çalıştığınız kurum kaç kişilik?",
    },
    "Kendi işim / serbest meslek": {
        "Facteur_8": "İşinizde uzmanlık gerektiren yazılımları (muhasebe, tasarım, e-ticaret paneli vb.) ne sıklıkla kullanıyorsunuz?",
        "Facteur_23": "İşinizdeki rolünüz hangisine daha yakın?",
        "Facteur_25": "İşinizde gizli veya önemli bilgilerle (müşteri verileri, finans, sözleşmeler vb.) ne kadar ilgileniyorsunuz?",
        "Facteur_26": "İşletmeniz (çalışanlarla birlikte) kaç kişilik?",
    },
    "Emekli": {
        "Facteur_8": "Günlük hayatınızda veya hobilerinizde uzmanlık gerektiren yazılımları (fotoğraf düzenleme, muhasebe, tasarım vb.) ne sıklıkla kullanıyorsunuz?",
        "Facteur_23": "Emekli olmadan önceki rolünüz hangisine daha yakındı?",
        "Facteur_25": "Şu an (dernek, aile işleri, gönüllülük vb.) gizli veya önemli bilgilerle ne kadar ilgileniyorsunuz?",
        "Facteur_26": "Emekli olmadan önce çalıştığınız kurum kaç kişilikti?",
    },
    "Şu an çalışmıyorum": {
        "Facteur_8": "Günlük hayatınızda uzmanlık gerektiren yazılımları (tasarım, muhasebe, ofis programları vb.) ne sıklıkla kullanıyorsunuz?",
        "Facteur_23": "Son işinizde ya da gönüllü çalışmalarda rolünüz hangisine daha yakındı?",
        "Facteur_25": "Gönüllü çalışmalarda, kurslarda veya aile işlerinde gizli ya da önemli bilgilerle ne kadar ilgileniyorsunuz?",
        "Facteur_26": "En son çalıştığınız veya okuduğunuz yer kaç kişilikti?",
    },
}


def question_text(key: str, profile: str | None) -> str:
    """Seçilen profile göre uyarlanmış soru metni; profil seçilmediyse genel metin."""
    default = next(t for k, _, t, _ in QUESTIONS if k == key)
    return PROFILE_TEXT.get(profile or "", {}).get(key, default)


DEMOGRAPHICS = {
    "Cinsiyet": ["Kadın", "Erkek", "Belirtmek istemiyorum"],
    "Yaş grubu": ["18-24", "25-34", "35-44", "45-54", "55-64", "65+"],
    "Eğitim düzeyi": ["İlkokul / Ortaokul", "Lise", "Ön lisans", "Lisans", "Yüksek lisans", "Doktora", "Belirtmek istemiyorum"],
}


class RiskModel:
    """Düzeltilmiş 15 özellikli model: sıralı kodlama (Likert) + one-hot (Q20, Q30) + standardize edilmiş lojistik regresyon."""

    def __init__(self):
        bundle = joblib.load(MODEL_DIR / "risk_model_v2.joblib")
        self.pipe = bundle["pipeline"]
        self.columns = bundle["columns"]
        self.nominal = set(bundle["nominal"])
        self.ref = bundle["ref_probs"]
        self.meta = bundle["meta"]
        self.cuts = np.quantile(self.ref, [1 / 3, 2 / 3])
        self.q_text = {k: t for k, _, t, _ in QUESTIONS}
        self.q_short = {k: SHORT[k] for k in SHORT}

    def _vector(self, a: dict) -> pd.DataFrame:
        row = {}
        for key, _, _, opts in QUESTIONS:
            if key in self.nominal:
                for _, fr in opts:
                    row[f"{key}={fr}"] = float(a[key] == fr)
            else:
                row[key] = float({fr: i for i, (_, fr) in enumerate(opts)}[a[key]])
        return pd.DataFrame([row])[self.columns]

    def predict(self, a: dict) -> dict:
        """a: {'Facteur_x': Fransızca anket değeri}"""
        X = self._vector(a)
        p = float(self.pipe.predict_proba(X)[0, 1])
        percentile = float((self.ref < p).mean() * 100)
        band = "Düşük" if p < self.cuts[0] else ("Orta" if p < self.cuts[1] else "Yüksek")
        # Soru bazlı katkı: katsayı x (standardize değer) -> log-odds katkısı (veri setinin ortalamasına göre)
        sc, lr = self.pipe[0], self.pipe[1]
        z = (X.values - sc.mean_) / sc.scale_
        contrib = pd.Series((z * lr.coef_)[0], index=self.columns)
        per_q = contrib.groupby(lambda c: c.split("=")[0]).sum().sort_values()
        return {"prob": p, "percentile": percentile, "band": band, "label": int(p >= 0.5), "contrib": per_q}


def advice(a: dict) -> list:
    """Kural tabanlı öneriler (anket yanıtlarından; model katsayılarından değil)."""
    out = []
    if any(a[k] in ("Souvent", "Toujours") for k in ("Facteur_1", "Facteur_3", "Facteur_5")):
        out.append(("🔒 Kişisel veri görünürlüğü", "Soyadı, telefon veya adres gibi bilgilerin herkese açık olması hedefli sosyal mühendislik saldırılarını kolaylaştırır. Profil gizlilik ayarlarını kısıtlayın."))
    if a["Facteur_17"] in ("Souvent", "Toujours"):
        out.append(("🎣 Ödül ve özel teklif tuzakları", "Beklenmedik ödül veya 'sadece size özel' fırsat vaat eden mesajlar yaygın bir oltalama yöntemidir; kaynağı doğrulamadan tıklamayın."))
    if a["Facteur_19"] in ("Jamais", "Rarement", "Parfois"):
        out.append(("⏸️ Dur ve doğrula", "Acil ve olağandışı isteklerde hemen harekete geçmeyin; talebi ikinci bir kanaldan (arama, yüz yüze) teyit edin."))
    if a["Facteur_13"] in ("Jamais",) or a["Facteur_13"].startswith(("Rarement", "Parfois")):
        out.append(("🔄 Güncellemeleri geciktirmeyin", "Otomatik güncellemeyi açarak bilinen güvenlik açıklarını kapatın."))
    if a["Facteur_11"] in ("Jamais",) or a["Facteur_11"].startswith("Rarement"):
        out.append(("📚 Farkındalık eğitimi", "Yılda en az bir kez güncel oltalama ve sosyal mühendislik örneklerini inceleyin."))
    if a["Facteur_9"] in ("Souvent", "Toujours"):
        out.append(("🛂 Yönetici yetkisi", "Günlük işler için standart kullanıcı hesabı kullanın; admin yetkisini yalnızca gerektiğinde kullanın."))
    if not out:
        out.append(("🛡️ Alışkanlıklarınızı koruyun", "Kritik hesaplarınızda iki faktörlü doğrulamayı (2FA) açık tutmaya devam edin."))
    return out
