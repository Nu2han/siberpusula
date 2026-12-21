"""Veritabanı katmanı (SQLAlchemy).

Varsayılan: proje klasöründe data/siberpusula.db (SQLite) — kurulum gerektirmez.
Bulut veritabanı (PostgreSQL / Supabase / Neon vb.) için DATABASE_URL tanımlayın:
  - .streamlit/secrets.toml  ->  DATABASE_URL = "postgresql+psycopg2://kullanici:sifre@host:5432/db"
  - veya ortam değişkeni DATABASE_URL
"""
import os
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from sqlalchemy import (Column, DateTime, Float, Integer, MetaData, String, Table,
                        create_engine, func, inspect, select, text)

from core import QUESTIONS, TARGET_QUESTIONS

BASE_DIR = Path(__file__).parent
DEFAULT_URL = f"sqlite:///{(BASE_DIR / 'data' / 'siberpusula.db').as_posix()}"
MODEL_VERSION = "risk_model_v2"

metadata = MetaData()

responses = Table(
    "responses", metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("created_at", DateTime(timezone=True), nullable=False),
    # Profil ve demografik bilgiler (isteğe bağlı)
    Column("profil", String(60)),
    Column("cinsiyet", String(40)),
    Column("yas_grubu", String(20)),
    Column("egitim", String(40)),
    # 15 anket maddesi — modelin kullandığı orijinal (Fransızca) PRISM-SE değerleri
    *[Column(key.lower(), String(120), nullable=False) for key, *_ in QUESTIONS],
    # Etiket soruları (modele girmez) ve bunlardan hesaplanan gerçek etiket
    *[Column(key.lower(), String(120)) for key, *_ in TARGET_QUESTIONS],
    Column("proxy_toplam", Integer),
    Column("proxy_etiket", Integer),
    # Model çıktısı
    Column("olasilik", Float, nullable=False),
    Column("yuzdelik", Float, nullable=False),
    Column("risk_duzeyi", String(10), nullable=False),
    Column("model_surumu", String(30), nullable=False),
)


def get_database_url() -> str:
    try:
        import streamlit as st
        url = st.secrets.get("DATABASE_URL")
        if url:
            return url
    except Exception:
        pass  # secrets.toml yoksa sorun değil
    return os.environ.get("DATABASE_URL", DEFAULT_URL)


def make_engine(url: str | None = None):
    url = url or get_database_url()
    if url.startswith("sqlite"):
        (BASE_DIR / "data").mkdir(exist_ok=True)
        engine = create_engine(url, connect_args={"check_same_thread": False})
    else:
        engine = create_engine(url, pool_pre_ping=True)
    metadata.create_all(engine)  # tablo yoksa oluşturur
    _add_missing_columns(engine)  # eski tabloya sonradan eklenen sütunları ekler (eski kayıtlar korunur)
    return engine


def _add_missing_columns(engine):
    existing = {c["name"] for c in inspect(engine).get_columns("responses")}
    with engine.begin() as conn:
        for col in responses.columns:
            if col.name not in existing:
                coltype = col.type.compile(dialect=engine.dialect)
                conn.execute(text(f'ALTER TABLE responses ADD COLUMN "{col.name}" {coltype}'))


def save_response(engine, demographics: dict, answers_fr: dict, result: dict,
                  target_fr: dict | None = None, proxy: tuple | None = None) -> int:
    row = {
        "created_at": datetime.now(timezone.utc),
        "profil": demographics.get("profil"),
        "cinsiyet": demographics.get("Cinsiyet"),
        "yas_grubu": demographics.get("Yaş grubu"),
        "egitim": demographics.get("Eğitim düzeyi"),
        **{k.lower(): v for k, v in answers_fr.items()},
        **{k.lower(): v for k, v in (target_fr or {}).items()},
        "proxy_toplam": proxy[0] if proxy else None,
        "proxy_etiket": proxy[1] if proxy else None,
        "olasilik": float(result["prob"]),
        "yuzdelik": float(result["percentile"]),
        "risk_duzeyi": result["band"],
        "model_surumu": MODEL_VERSION,
    }
    with engine.begin() as conn:
        res = conn.execute(responses.insert().values(**row))
        return int(res.inserted_primary_key[0])


def count_responses(engine) -> int:
    with engine.connect() as conn:
        return int(conn.execute(select(func.count()).select_from(responses)).scalar_one())


def load_responses(engine) -> pd.DataFrame:
    with engine.connect() as conn:
        df = pd.read_sql(select(responses).order_by(responses.c.id.desc()), conn)
    # Kayıtlar UTC saatiyle tutulur; tabloda Türkiye saati (UTC+3) gösterilir.
    df["created_at"] = (pd.to_datetime(df["created_at"], utc=True) + pd.Timedelta(hours=3)).dt.tz_localize(None).dt.floor("s")
    return df.rename(columns={"created_at": "tarih (TR saati)"})
