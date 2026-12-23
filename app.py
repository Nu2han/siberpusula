import hmac
import os
import random

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

from core import (QUESTIONS, TARGET_QUESTIONS, DEMOGRAPHICS, PROFILES, SHORT, RiskModel, advice,
                  proxy_label, question_text)
import db
import tasarim

st.set_page_config(page_title="SiberPusula", page_icon="🧭", layout="wide")

# Çeviri kapatma + hareketli arka plan betiği ve tasarım CSS'i (tasarim.py)
_HEAD = tasarim.head_script()
if hasattr(st, "iframe"):
    st.iframe(_HEAD, height=1)
else:  # eski Streamlit sürümleri
    import streamlit.components.v1 as components
    components.html(_HEAD, height=0)

st.markdown(tasarim.CSS, unsafe_allow_html=True)

@st.cache_resource
def get_model():
    return RiskModel()


@st.cache_resource
def get_engine():
    return db.make_engine()


def get_admin_password():
    try:
        pw = st.secrets.get("ADMIN_PASSWORD")
        if pw:
            return pw
    except Exception:
        pass
    return os.environ.get("ADMIN_PASSWORD")


model = get_model()
LABEL2FR = {k: {tr: fr for tr, fr in opts} for k, _, _, opts in QUESTIONS}
KEYS = [q[0] for q in QUESTIONS]
T_LABEL2FR = {k: {tr: fr for tr, fr in opts} for k, _, opts in TARGET_QUESTIONS}
T_KEYS = [q[0] for q in TARGET_QUESTIONS]
N_TOTAL = len(QUESTIONS) + len(TARGET_QUESTIONS)

def connect_db():
    """Veritabanına sadece gerektiğinde (kayıt veya Kayıtlar sekmesi) bağlanır; sayfa açılışını yavaşlatmaz.
    Bağlanılamazsa (None, hata) döner; değerlendirme yine de çalışır."""
    try:
        return get_engine(), None
    except Exception as e:
        return None, str(e)


def a_fr_high(value: str, prefixes: tuple) -> bool:
    """Yanıt (Fransızca değer) yüksek uçtaki seçeneklerden biri mi?"""
    return value.startswith(prefixes)


def hide_result():
    st.session_state["show_result"] = False


def fill_sample():
    for k, _, _, opts in QUESTIONS:
        st.session_state[k] = random.choice(opts)[0]
    for k, _, opts in TARGET_QUESTIONS:
        st.session_state[k] = random.choice(opts)[0]
    hide_result()


def clear_form():
    for k in KEYS + T_KEYS:
        st.session_state[k] = None
    for name in DEMOGRAPHICS:
        st.session_state["demo_" + name] = None
    st.session_state["profil"] = None
    st.session_state["consent"] = False
    hide_result()


def start():
    st.session_state["show_result"] = True
    st.session_state["pending_save"] = True


st.markdown(f'<div class="sp-top"><div class="sp-brand">{tasarim.logo()}<span>SiberPusula</span></div>'
            '<span class="sp-proto">Prototip</span></div>', unsafe_allow_html=True)

# --- Yönetici girişi: "Kayıtlar" sekmesi katılımcılara görünmez.
# Adresin sonuna ?panel=1 eklenince şifre kutusu çıkar; doğru şifreyle sekme bu tarayıcı oturumunda açılır.
admin_pw = get_admin_password()
is_admin = bool(st.session_state.get("yonetici"))
if not is_admin and st.query_params.get("panel") == "1":
    with st.container(key="card_login"):
        st.markdown('<div class="sec" lang="tr">Yönetici girişi</div>', unsafe_allow_html=True)
        if not admin_pw:
            st.info("Şifre tanımlı değil: `.streamlit/secrets.toml` dosyasına `ADMIN_PASSWORD = \"...\"` ekleyin.")
        else:
            pw = st.text_input("Yönetici şifresi", type="password")
            if pw:
                if hmac.compare_digest(pw.encode(), str(admin_pw).encode()):
                    st.session_state["yonetici"] = True
                    st.rerun()
                st.error("Şifre yanlış.")

tab_names = ["Değerlendirme", "Model ve yöntem hakkında"] + (["Kayıtlar"] if is_admin else [])
tabs = st.tabs(tab_names)
tab_form, tab_about = tabs[0], tabs[1]
tab_admin = tabs[2] if is_admin else None

with tab_form:
    st.markdown('<div class="sp-eyebrow">SİBER DEĞERLENDİRME</div>'
                '<h1 class="sp-h1">Siber risk profilinizi daha iyi anlayın.</h1>'
                '<p class="sp-lead">Öğrenci, çalışan, emekli… herkes için. PRISM-SE anketinden seçilen 15 maddeyi ve '
                '4 kısa araştırma sorusunu yanıtlayın; sonuç anında hesaplanır.</p>', unsafe_allow_html=True)

    # --- 01 · Profil ve demografik bilgiler
    with st.container(key="card_profile"):
        st.markdown('<div class="sec" lang="tr">01 · Sizi tanıyalım</div>'
                    '<div class="sp-ctitle">Şu anki durumunuz hangisi?</div>', unsafe_allow_html=True)
        profile = st.radio("Şu anki durumunuz hangisi?", PROFILES, index=None, horizontal=True, key="profil",
                           label_visibility="collapsed")
        dcols = st.columns(len(DEMOGRAPHICS))
        for c, (name, opts) in zip(dcols, DEMOGRAPHICS.items()):
            c.selectbox(name, opts, index=None, placeholder="Seçiniz", key="demo_" + name)
        st.caption("Anket 18 yaş ve üzeri içindir. Eğitim düzeyi için mezun olduğunuz ya da şu an okuduğunuz düzeyi seçin. "
                   "Bu alanlar isteğe bağlıdır ve risk skorunu etkilemez. Durum seçimi yalnızca iş/okul ile ilgili "
                   "soruların ifadesini size uygun hâle getirir.")

    # --- 02 · Anket maddeleri
    with st.container(key="card_questions"):
        st.markdown('<div class="sec" lang="tr">02 · Anket maddeleri</div>', unsafe_allow_html=True)
        answers_tr, last_sec = {}, None
        for i, (key, sec, _, opts) in enumerate(QUESTIONS, 1):
            if sec != last_sec:
                cls = "sp-ctitle" if last_sec is None else "sp-ctitle sub"
                st.markdown(f'<div class="{cls}">{sec}</div>', unsafe_allow_html=True)
                last_sec = sec
            # Soru metni profile göre değişir; widget etiketi sabit kalır ki profil değişince yanıt silinmesin.
            st.markdown(f'<div class="q">{i}. {question_text(key, profile)}</div>', unsafe_allow_html=True)
            labels = [t for t, _ in opts]
            common = dict(index=None, key=key, on_change=hide_result, label_visibility="collapsed")
            if max(len(t) for t in labels) <= 20:
                answers_tr[key] = st.radio(f"Soru {i}", labels, horizontal=True, **common)
            else:
                answers_tr[key] = st.selectbox(f"Soru {i}", labels, placeholder="Seçiniz", **common)

    # --- 03 · Araştırma soruları (etiket): modele girmez, sonuçtan ÖNCE sorulur
    with st.container(key="card_target"):
        st.markdown('<div class="sec" lang="tr">03 · Araştırma soruları</div>'
                    '<div class="sp-ctitle">Son 4 soru</div>', unsafe_allow_html=True)
        st.caption("Bu sorular sonucunuzu etkilemez. Modelin Türkiye'deki katılımcılarda ne kadar doğru tahmin "
                   "yaptığını ölçmek için kullanılır.")
        target_tr = {}
        for j, (key, text, opts) in enumerate(TARGET_QUESTIONS, len(QUESTIONS) + 1):
            st.markdown(f'<div class="q">{j}. {text}</div>', unsafe_allow_html=True)
            labels = [t for t, _ in opts]
            common = dict(index=None, key=key, on_change=hide_result, label_visibility="collapsed")
            if max(len(t) for t in labels) <= 20:
                target_tr[key] = st.radio(f"Soru {j}", labels, horizontal=True, **common)
            else:
                target_tr[key] = st.selectbox(f"Soru {j}", labels, placeholder="Seçiniz", **common)

    # --- 04 · Değerlendirme (soruların altında)
    done = sum(v is not None for v in answers_tr.values()) + sum(v is not None for v in target_tr.values())
    with st.container(key="card_eval"):
        st.markdown('<div class="sec" lang="tr">04 · Değerlendirme</div>', unsafe_allow_html=True)
        st.write(f"Yanıtlanan maddeler: **{done} / {N_TOTAL}**")
        st.progress(done / N_TOTAL)
        st.checkbox("Yanıtlarımın kimliğim olmadan (ad, e-posta, IP kaydedilmez) araştırma amacıyla veritabanına "
                    "kaydedilmesini onaylıyorum.", key="consent")
        if is_admin:  # "Örnek doldur" yalnızca test için; katılımcılar rastgele yanıt kaydetmesin
            b1, b2, b3 = st.columns([2, 1, 1])
            b2.button("Örnek doldur", width="stretch", on_click=fill_sample)
        else:
            b1, b3 = st.columns([2, 1])
        b1.button("Sonucumu göster", type="primary", disabled=done < N_TOTAL, width="stretch", on_click=start)
        b3.button("Formu temizle", width="stretch", on_click=clear_form)
        if done < N_TOTAL:
            st.caption(f"Başlatmak için kalan {N_TOTAL - done} maddeyi yanıtlayın. Onay vermezseniz sonuç yine "
                       "gösterilir ama hiçbir şey kaydedilmez.")
    st.markdown('<div class="note"><b>ⓘ Bu bir teşhis değildir.</b> Sonuç, anket yanıtlarından üretilen davranışsal bir '
                '<i>proxy</i> (güven, hızlı yanıt, yardımseverlik, bağlantı tıklama) tahminidir. '
                'Kişisel güvenlik kararı için tek başına kullanılmamalıdır.</div>', unsafe_allow_html=True)

    if st.session_state.get("show_result") and done == N_TOTAL:
        ans_fr = {k: LABEL2FR[k][v] for k, v in answers_tr.items()}
        r = model.predict(ans_fr)  # yalnızca 15 madde; etiket soruları modele girmez
        target_fr = {k: T_LABEL2FR[k][v] for k, v in target_tr.items()}
        proxy = proxy_label(target_fr)

        # Veritabanına kayıt: yalnızca onay varsa ve her "başlat" tıklamasında bir kez
        demo = {name: st.session_state.get("demo_" + name) for name in DEMOGRAPHICS}
        demo["profil"] = profile
        signature = repr((sorted(demo.items()), sorted(ans_fr.items()), sorted(target_fr.items())))
        pending = st.session_state.pop("pending_save", False)
        if pending and st.session_state.get("last_saved") == signature:
            st.info("Bu yanıtlar zaten kaydedildi; aynı yanıtlar ikinci kez kaydedilmez.")
        elif pending and st.session_state.get("consent"):
            engine, db_error = connect_db()
            if engine is None:
                st.warning(f"Yanıtınız kaydedilemedi (veritabanı bağlantısı yok): {db_error}")
            else:
                try:
                    rid = db.save_response(engine, demo, ans_fr, r, target_fr, proxy)
                    st.session_state["last_saved"] = signature
                    st.toast(f"Yanıtlarınız kaydedildi (kayıt no: {rid}). Teşekkürler!", icon="✅")
                except Exception as e:
                    st.warning(f"Yanıtınız kaydedilemedi: {e}")

        st.divider()
        st.subheader("📊 Sonucunuz")
        m1, m2, m3 = st.columns(3)
        m1.metric("Tahmini proxy-risk olasılığı", f"%{r['prob'] * 100:.1f}")
        m2.metric("Veri setine göre konum", f"%{r['percentile']:.0f}. yüzdelik",
                  help="Kaynak veri setindeki katılımcıların bu oranından daha yüksek skor aldınız.")
        m3.markdown(f'<div class="card"><div class="sec" lang="tr">Risk düzeyi</div>'
                    f'<span class="badge badge-{r["band"]}">{r["band"]}</span></div>', unsafe_allow_html=True)
        st.progress(min(max(r["prob"], 0.0), 1.0))
        st.caption(f"Veri setinde proxy-yüksek katılımcı oranı %{model.meta['pos_rate'] * 100:.0f}. "
                   "Düşük/Orta/Yüksek, veri setindeki skor dağılımının üçte birlik dilimlerine göre belirlenir; mutlak bir eşik değildir.")

        st.subheader("🔍 Skorunuzu hangi yanıtlar etkiledi?")
        contrib = r["contrib"]
        cdf = pd.DataFrame({"Soru": [SHORT[k] for k in contrib.index], "Katkı": contrib.values})
        cdf["Yön"] = np.where(cdf["Katkı"] >= 0, "Riski artırdı", "Riski azalttı")
        chart = (
            alt.Chart(cdf)
            .mark_bar(cornerRadius=3)
            .encode(
                x=alt.X("Katkı:Q", title="Skora etkisi (ortalama bir katılımcıya göre)"),
                y=alt.Y("Soru:N", sort=alt.EncodingSortField(field="Katkı", order="descending"), title=None,
                        axis=alt.Axis(labelLimit=220, labelOverlap=False, labelFontSize=13)),
                color=alt.Color("Yön:N", scale=alt.Scale(domain=["Riski artırdı", "Riski azalttı"],
                                                         range=["#c2410c", "#0f766e"]),
                                legend=alt.Legend(orient="top", title=None)),
                tooltip=["Soru", alt.Tooltip("Katkı:Q", format="+.2f"), "Yön"],
            )
            .properties(height=34 * len(cdf))
        )
        st.altair_chart(chart, width="stretch")
        st.caption("Sorular, skorunuza etkisi en büyük olandan en küçüğe sıralanmıştır. Turuncu çubuk: yanıtınız skoru "
                   "veri setinin ortalamasına göre yükseltir; yeşil: düşürür. Bunlar modelin veri setinde bulduğu "
                   "istatistiksel ilişkilerdir, nedensel değildir.")

        # İyi güvenlik alışkanlıkları modelde skoru yükseltiyor görünebilir: kullanıcıya açıkla.
        good_habits = {
            "Facteur_19": a_fr_high(ans_fr["Facteur_19"], ("Souvent", "Toujours")),
            "Facteur_13": a_fr_high(ans_fr["Facteur_13"], ("Souvent", "Toujours")),
            "Facteur_11": a_fr_high(ans_fr["Facteur_11"], ("Souvent", "Régulièrement")),
        }
        flagged = [SHORT[k] for k, good in good_habits.items() if good and contrib.get(k, 0) > 0]
        if flagged:
            st.markdown(
                '<div class="note"><b>ⓘ Neden iyi alışkanlıklarım skoru yükseltiyor?</b> '
                f'Grafikte <b>{", ".join(flagged)}</b> turuncu görünüyor. Bu alışkanlıklar sizi korur; sürdürün. '
                'Modelin eğitildiği ankette bu soruları "sık sık / her zaman" diye işaretleyen kişiler, risk '
                'davranışlarını soran sorularda da yüksek işaretleme eğilimindeydi (cevap tarzı yanlılığı). '
                'Model bu istatistiksel örüntüyü öğrenmiştir; alışkanlığın kendisinin riskli olduğunu göstermez.</div>',
                unsafe_allow_html=True)

        st.subheader("💡 Güvenlik önerileri")
        st.caption("Bu öneriler modelden bağımsızdır; yanıtlarınıza göre, genel kabul görmüş güvenlik uygulamalarından seçilir.")
        for title, body in advice(ans_fr):
            st.info(f"**{title}** — {body}")

with tab_about:
    meta = model.meta
    st.subheader("Veri ve model")
    st.markdown(f"""
- **Veri:** PRISM-SE anketi, N = {meta['n']:,} katılımcı, 35 madde (5 boyut).
- **Hedef (proxy):** Q15 güven, Q31 yanıt hızı, Q32 yardımseverlik, Q33 bağlantı tıklama maddelerinin eşit ağırlıklı ortalamasına göre yüksek-proxy sınıfı (katılımcıların ≈%{meta['pos_rate'] * 100:.0f}'i). Bu dört madde girdilerden çıkarılmıştır.
- **Girdiler:** Seçilmiş 15 madde. Frekans/derece soruları sıralı sayı, motivasyon (Q20) ve iletişim kanalı (Q30) one-hot olarak kodlanır.
- **Araştırma soruları (16–19):** Hedefi oluşturan dört madde (Q15 güven, Q31 yanıt hızı, Q32 yardımseverlik, Q33 bağlantı tıklama) modele verilmez; yalnızca etiket olarak kaydedilir. Toplam puan (0–16) 7 veya üstüyse etiket "riskli"dir (eğitim verisiyle aynı kural). Bu etiketlerle modelin Türkiye verisinde dış doğrulaması yapılır.
- **Herkese uygun ifade:** İş/okul bağlamlı maddelerin metni seçilen duruma (öğrenci, çalışan, emekli…) göre uyarlanır; seçenekler ve modele giden değerler aynı kalır.
- **Dikkat çeken bulgu:** Sıralı maddelerin tümünün katsayısı pozitiftir; doğrulama, güncelleme ve eğitim de dahil. Bu, büyük olasılıkla cevap tarzı yanlılığından (her maddede ölçeğin üst ucunu işaretleme eğilimi) kaynaklanır. Öneriler bu nedenle modelden bağımsız, kurala dayalı olarak verilir.
- **Model:** Standardize edilmiş, L2 düzenlemeli lojistik regresyon (C = {meta['C']}).
- **10 katlı çapraz doğrulama:** AUC {meta['cv_auc']} · Brier {meta['cv_brier']} · ECE {meta['cv_ece']}.
- **Makale referansı (31 özellikli PRISM-SE, iç içe CV):** AUC 0,873 · Brier 0,138 · ECE 0,022. 15 özellikli bu model biraz daha düşük AUC verir.
""")
    st.warning("Sınırlılıklar: hedef gerçek saldırı sonucu değil anket tabanlı bir proxy'dir. Proxy tanımı ve eşik, ek materyaldeki "
               "açıklamadan yeniden kurulmuştur (≈478 pozitif, makalede 480). Kaynak örneklem iş ortamındaki katılımcılardan "
               "oluştuğu için öğrenci, emekli veya çalışmayan kişilerde sonuçlar daha temkinli yorumlanmalıdır.")


def admin_logout():
    st.session_state["yonetici"] = False
    st.query_params.clear()


if tab_admin is not None:
    with tab_admin:
        h1, h2 = st.columns([4, 1])
        h1.subheader("Toplanan yanıtlar")
        h2.button("Çıkış yap", width="stretch", on_click=admin_logout)
        engine, db_error = connect_db()
        if engine is None:
            st.error(f"Veritabanına bağlanılamadı: {db_error}")
        else:
            df = db.load_responses(engine)
            k1, k2 = st.columns(2)
            k1.metric("Toplam kayıt", len(df))
            if len(df):
                k2.metric("Ortalama olasılık", f"%{df['olasilik'].mean() * 100:.1f}")
                # --- Dış doğrulama: etiketli kayıtlarda model ne kadar doğru?
                lab = df.dropna(subset=["proxy_etiket"])
                st.markdown("**Dış doğrulama (Türkiye verisi)**")
                v1, v2, v3 = st.columns(3)
                v1.metric("Etiketli kayıt", len(lab))
                if len(lab):
                    y, p = lab["proxy_etiket"].astype(int), lab["olasilik"]
                    v2.metric("Riskli oranı (etiket)", f"%{y.mean() * 100:.0f}")
                    if y.nunique() == 2:
                        from sklearn.metrics import roc_auc_score
                        v3.metric("AUC", f"{roc_auc_score(y, p):.3f}", help="Eğitim verisinde (Fransa) AUC 0,858 idi.")
                    st.caption(f"Model, araştırma sorularını görmeden tahmin yapar; AUC bu tahminlerin gerçek etiketle ne kadar "
                               f"uyuştuğunu gösterir (0,5 = yazı-tura, 1 = kusursuz). "
                               + ("Kayıt sayısı 30'un altındayken bu değer güvenilir değildir." if len(lab) < 30 else ""))
                st.markdown("**Risk düzeyi dağılımı**")
                st.bar_chart(df["risk_duzeyi"].value_counts().reindex(["Düşük", "Orta", "Yüksek"], fill_value=0),
                             color="#0f766e")
                if df["profil"].notna().any():
                    st.markdown("**Profillere göre kayıt sayısı**")
                    st.bar_chart(df["profil"].fillna("Belirtilmedi").value_counts(), horizontal=True, color="#0f766e")
                st.dataframe(df, width="stretch", hide_index=True)
                st.download_button("CSV olarak indir", df.to_csv(index=False).encode("utf-8-sig"),
                                   file_name="siberpusula_yanitlar.csv", mime="text/csv")
