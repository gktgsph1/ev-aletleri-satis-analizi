"""CSV verisini SQLite veritabanına yükler."""
import sqlite3
import pandas as pd

df = pd.read_csv("../data/satis_verisi.csv")
conn = sqlite3.connect("../data/satis.db")
df.to_sql("satislar", conn, if_exists="replace", index=False)

print(f"{len(df):,} satır 'satislar' tablosuna yüklendi.")
print("Tablo yapısı:")
print(pd.read_sql("PRAGMA table_info(satislar)", conn))
conn.close()
