"""
Ev Aletleri Satış Verisi - Temizleme, Analiz ve Görselleştirme
-----------------------------------------------------------------
Bu script:
  1) Ham veriyi okur ve kalite sorunlarını tespit edip düzeltir
  2) Temel iş sorularını pandas ile cevaplar
  3) Sonuçları grafik olarak kaydeder (outputs/ klasörüne)
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

pd.set_option("display.float_format", lambda x: f"{x:,.0f}")

# ------------------------------------------------------------------
# 1) VERİYİ OKU VE KALİTESİNİ İNCELE
# ------------------------------------------------------------------
df = pd.read_csv("../data/satis_verisi.csv", parse_dates=["tarih"])

print("=== VERİ KALİTESİ RAPORU (temizlik öncesi) ===")
print(f"Toplam satır: {len(df):,}")
print(f"Tekrar eden (duplicate) satır sayısı: {df.duplicated().sum()}")
print(f"Eksik değer içeren sütunlar:\n{df.isna().sum()[df.isna().sum() > 0]}")

# ------------------------------------------------------------------
# 2) TEMİZLEME
# ------------------------------------------------------------------
onceki_satir = len(df)
df = df.drop_duplicates()
print(f"\n{onceki_satir - len(df)} tekrar eden satır kaldırıldı.")

# indirim_orani eksikse, o satış için indirim uygulanmamış kabul ediyoruz (0)
# Not: Bu varsayımı README'de belirtmek gerekir - gerçek bir projede bu kararı
# iş birimiyle teyit etmek gerekirdi.
df["indirim_orani"] = df["indirim_orani"].fillna(0)

print("\n=== VERİ KALİTESİ RAPORU (temizlik sonrası) ===")
print(f"Toplam satır: {len(df):,}")
print(f"Eksik değer: {df.isna().sum().sum()}")

# Yıl / Ay kolonu ekleyelim (analiz için kullanışlı)
df["yil"] = df["tarih"].dt.year
df["ay"] = df["tarih"].dt.month
df["yil_ay"] = df["tarih"].dt.to_period("M").astype(str)

# ------------------------------------------------------------------
# 3) TEMEL İÇGÖRÜLER
# ------------------------------------------------------------------
print("\n=== TEMEL İÇGÖRÜLER ===")

toplam_ciro = df["toplam_tutar"].sum()
print(f"Toplam ciro (2024-2025): {toplam_ciro:,.0f} TL")

en_iyi_urun = df.groupby("urun")["toplam_tutar"].sum().idxmax()
en_iyi_urun_ciro = df.groupby("urun")["toplam_tutar"].sum().max()
print(f"En çok ciro getiren ürün: {en_iyi_urun} ({en_iyi_urun_ciro:,.0f} TL)")

yillik_karsilastirma = df.groupby("yil")["toplam_tutar"].sum()
buyume = (yillik_karsilastirma[2025] / yillik_karsilastirma[2024] - 1) * 100
print(f"2024 -> 2025 yıllık ciro büyümesi: %{buyume:.1f}")

en_iyi_bolge = df.groupby("bolge")["toplam_tutar"].sum().idxmax()
print(f"En yüksek cirolu bölge: {en_iyi_bolge}")

# ------------------------------------------------------------------
# 4) GÖRSELLEŞTİRME
# ------------------------------------------------------------------
plt.style.use("seaborn-v0_8-whitegrid")

# --- Grafik 1: Aylık ciro trendi (mevsimsellik + kampanya etkisi görünür) ---
aylik = df.groupby("yil_ay")["toplam_tutar"].sum().reset_index()
fig, ax = plt.subplots(figsize=(11, 5))
ax.plot(aylik["yil_ay"], aylik["toplam_tutar"], marker="o", color="#2C6E91", linewidth=2)
ax.set_title("Aylık Ciro Trendi (2024-2025)", fontsize=14, fontweight="bold")
ax.set_xlabel("Yıl-Ay")
ax.set_ylabel("Ciro (TL)")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x/1e6:.1f}M"))
plt.xticks(rotation=60, ha="right")
plt.tight_layout()
plt.savefig("../outputs/aylik_ciro_trendi.png", dpi=150)
plt.close()

# --- Grafik 2: Ürün bazında ciro (bar chart) ---
urun_ciro = df.groupby("urun")["toplam_tutar"].sum().sort_values(ascending=True)
fig, ax = plt.subplots(figsize=(9, 5))
ax.barh(urun_ciro.index, urun_ciro.values, color="#4C9A6A")
ax.set_title("Ürün Bazında Toplam Ciro (2024-2025)", fontsize=14, fontweight="bold")
ax.set_xlabel("Ciro (TL)")
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x/1e6:.0f}M"))
plt.tight_layout()
plt.savefig("../outputs/urun_bazinda_ciro.png", dpi=150)
plt.close()

# --- Grafik 3: Bölge payı (pie chart) ---
bolge_ciro = df.groupby("bolge")["toplam_tutar"].sum().sort_values(ascending=False)
fig, ax = plt.subplots(figsize=(7, 7))
ax.pie(bolge_ciro.values, labels=bolge_ciro.index, autopct="%1.1f%%", startangle=90,
       colors=plt.cm.Set2.colors)
ax.set_title("Bölgelere Göre Ciro Dağılımı", fontsize=14, fontweight="bold")
plt.tight_layout()
plt.savefig("../outputs/bolge_dagilimi.png", dpi=150)
plt.close()

print("\n3 grafik outputs/ klasörüne kaydedildi.")

# Temizlenmiş veriyi Excel raporu için kaydedelim
df.to_csv("../outputs/temizlenmis_veri.csv", index=False, encoding="utf-8-sig")
print("Temizlenmiş veri outputs/temizlenmis_veri.csv olarak kaydedildi.")
