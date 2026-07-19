import sqlite3
import pandas as pd

conn = sqlite3.connect("../data/satis.db")

with open("analiz_sorgulari.sql", encoding="utf-8") as f:
    sql_text = f.read()

# ';' ile ayrılmış sorguları tek tek çalıştıralım, yorum bloklarını başlık olarak kullanalım
sorgular = [q.strip() for q in sql_text.split(";") if q.strip()]

for i, sorgu in enumerate(sorgular, 1):
    print(f"\n{'='*60}\nSORGU {i}\n{'='*60}")
    try:
        result = pd.read_sql(sorgu, conn)
        print(result.head(10).to_string(index=False))
    except Exception as e:
        print(f"HATA: {e}")

conn.close()
