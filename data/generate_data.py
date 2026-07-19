"""
Sentetik Ev Aletleri Satış Verisi Üretici
-------------------------------------------
Bu script gerçek bir şirket verisi DEĞİLDİR - proje/portföy amaçlı,
gerçekçi paternler içeren (mevsimsellik, bölgesel farklar, kampanya
etkisi) sentetik bir veri seti üretir.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

np.random.seed(42)  # Aynı sonuçları tekrar üretebilmek için sabit tohum

# --- Referans veriler -------------------------------------------------

urunler = {
    "Buzdolabı":        {"kategori": "Beyaz Eşya", "ort_fiyat": 28000, "kis_carpani": 1.05},
    "Çamaşır Makinesi": {"kategori": "Beyaz Eşya", "ort_fiyat": 18000, "kis_carpani": 1.00},
    "Bulaşık Makinesi": {"kategori": "Beyaz Eşya", "ort_fiyat": 15000, "kis_carpani": 1.00},
    "Fırın":            {"kategori": "Ankastre",   "ort_fiyat": 12000, "kis_carpani": 1.10},
    "Kurutma Makinesi": {"kategori": "Beyaz Eşya", "ort_fiyat": 20000, "kis_carpani": 1.15},
    "Klima":            {"kategori": "İklimlendirme", "ort_fiyat": 22000, "kis_carpani": 0.35},  # yazın çok satar
    "Elektrikli Süpürge": {"kategori": "Küçük Ev Aleti", "ort_fiyat": 4500, "kis_carpani": 1.05},
    "Mikrodalga Fırın": {"kategori": "Küçük Ev Aleti", "ort_fiyat": 3200, "kis_carpani": 1.05},
}

bolgeler = ["Marmara", "İç Anadolu", "Ege", "Akdeniz", "Karadeniz", "Doğu Anadolu", "Güneydoğu Anadolu"]
bolge_agirlik = [0.30, 0.18, 0.15, 0.12, 0.10, 0.08, 0.07]  # Marmara en yoğun nüfuslu/satışlı bölge

kanallar = ["Yetkili Bayi", "Online Mağaza", "Zincir Market", "Kendi Mağazası"]
kanal_agirlik = [0.40, 0.25, 0.20, 0.15]

# --- Satır üretimi ------------------------------------------------------

satirlar = []
baslangic = datetime(2024, 1, 1)
gun_sayisi = (datetime(2025, 12, 31) - baslangic).days + 1

satis_id = 100000

for gun_ofset in range(gun_sayisi):
    tarih = baslangic + timedelta(days=gun_ofset)
    ay = tarih.month

    # Kampanya dönemleri: Kasım (11.11 / Black Friday) ve Ağustos (yaz kampanyası)
    kampanya_carpani = 1.6 if ay == 11 else (1.3 if ay == 8 else 1.0)

    # Her gün için rastgele sayıda satış işlemi (hafta sonları biraz daha yoğun)
    hafta_sonu = tarih.weekday() >= 5
    gunluk_islem = np.random.poisson(35 if hafta_sonu else 25)

    for _ in range(gunluk_islem):
        urun_adi = np.random.choice(list(urunler.keys()))
        urun = urunler[urun_adi]

        # Kışın (Ara-Şub) klima az satar, ısıtma/beyaz eşya normal seyreder
        mevsim_carpani = urun["kis_carpani"] if ay in (12, 1, 2) else (
            1.7 if (urun_adi == "Klima" and ay in (6, 7, 8)) else 1.0
        )

        adet = np.random.choice([1, 2, 3], p=[0.85, 0.12, 0.03])
        birim_fiyat = round(urun["ort_fiyat"] * np.random.uniform(0.9, 1.15) * kampanya_carpani, -1)

        bolge = np.random.choice(bolgeler, p=bolge_agirlik)
        kanal = np.random.choice(kanallar, p=kanal_agirlik)

        # İndirim oranı: kampanya aylarında daha yüksek olasılıkla indirim var
        indirim_ihtimali = 0.5 if ay in (11, 8) else 0.15
        indirim_orani = np.random.choice([0, 0.05, 0.10, 0.15, 0.20],
                                          p=[1 - indirim_ihtimali, indirim_ihtimali*0.35,
                                             indirim_ihtimali*0.30, indirim_ihtimali*0.20,
                                             indirim_ihtimali*0.15])

        # Mevsimsellik + kampanya etkisini satış OLASILIĞINA da yansıtalım:
        # Bu ürün bugün gerçekten satılmış olsun mu? (mevsim_carpani düşükse bazılarını eleyelim)
        if np.random.random() > min(mevsim_carpani / 1.7, 1.0) * 0.9 + 0.1:
            continue

        toplam_tutar = round(birim_fiyat * adet * (1 - indirim_orani), 2)

        satirlar.append({
            "satis_id": satis_id,
            "tarih": tarih.strftime("%Y-%m-%d"),
            "urun": urun_adi,
            "kategori": urun["kategori"],
            "bolge": bolge,
            "satis_kanali": kanal,
            "adet": adet,
            "birim_fiyat": birim_fiyat,
            "indirim_orani": indirim_orani,
            "toplam_tutar": toplam_tutar,
        })
        satis_id += 1

df = pd.DataFrame(satirlar)

# Gerçekçilik için: verinin ~%1'ine kasıtlı eksik değer / veri kalitesi sorunu ekleyelim
# (Python temizleme adımında bunları göstereceğiz)
eksik_index = np.random.choice(df.index, size=int(len(df) * 0.01), replace=False)
df.loc[eksik_index, "indirim_orani"] = np.nan

cift_index = np.random.choice(df.index, size=5, replace=False)
df = pd.concat([df, df.loc[cift_index]], ignore_index=True)  # yanlışlıkla tekrarlanan kayıtlar

df.to_csv("/home/claude/ev-aletleri-satis-analizi/data/satis_verisi.csv", index=False, encoding="utf-8-sig")

print(f"Toplam satır sayısı: {len(df):,}")
print(f"Tarih aralığı: {df['tarih'].min()} → {df['tarih'].max()}")
print(f"Toplam ciro (yaklaşık): {df['toplam_tutar'].sum():,.0f} TL")
print("\nİlk 5 satır:")
print(df.head())
