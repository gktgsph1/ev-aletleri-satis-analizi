# Ev Aletleri Satış Analizi

SQL, Python ve Excel kullanarak uçtan uca bir satış verisi analizi: veri
temizleme, iş sorularını SQL ile cevaplama, Python ile görselleştirme ve
yönetici özetini formüllü bir Excel raporunda sunma.

> **Not:** Bu projede kullanılan veri seti **sentetik**tir (`data/generate_data.py`
> ile üretilmiştir), gerçek bir şirketin verisi değildir. Mevsimsellik, kampanya
> etkisi ve bölgesel dağılım gibi gerçekçi paternler bilinçli olarak eklenmiştir.

## Proje Amacı

Bir ev aletleri şirketinin 2024-2025 satış verisini kullanarak şu soruları
cevaplamak:

- Hangi ürün en çok ciro getiriyor?
- Aylara göre satışlarda nasıl bir mevsimsellik / kampanya etkisi var?
- Hangi bölge ve satış kanalı en performanslı?
- 2024'ten 2025'e büyüme nasıl gerçekleşti?

## Kullanılan Araçlar

- **SQL (SQLite)** — Veri sorgulama: `GROUP BY`, `JOIN` mantığı, window
  function'lar (`RANK`, `LAG`)
- **Python (pandas, matplotlib)** — Veri temizleme, keşifsel analiz, görselleştirme
- **Excel (openpyxl)** — Formüllü, biçimlendirilmiş yönetici özeti raporu

## Bulgular (Özet)

- **En çok ciro getiren ürün:** Buzdolabı (~58,7M TL / 2 yıl)
- **En yüksek cirolu bölge:** Marmara (toplam cironun ~%29,5'i)
- **Kampanya etkisi:** Ağustos ve Kasım aylarında ciro belirgin şekilde
  yükseliyor — yaz kampanyası ve 11.11 dönemleriyle örtüşüyor
- **Veri kalitesi:** Ham veride 5 tekrarlanan kayıt ve 132 eksik değer tespit
  edilip temizlendi (bkz. `notebooks/analiz.py`)

## Proje Yapısı

```
ev-aletleri-satis-analizi/
├── data/
│   ├── generate_data.py      # Sentetik veri üretici
│   └── satis_verisi.csv      # Ham veri (üretilen)
├── sql/
│   ├── load_db.py            # CSV -> SQLite yükleyici
│   └── analiz_sorgulari.sql  # İş sorularını cevaplayan SQL sorguları
├── notebooks/
│   ├── analiz.py             # Veri temizleme + görselleştirme
│   └── excel_raporu.py       # Excel raporu üretici
├── outputs/
│   ├── *.png                 # Grafikler
│   └── ev_aletleri_satis_raporu.xlsx  # Yönetici özeti raporu
└── README.md
```

## Nasıl Çalıştırılır

```bash
pip install pandas numpy matplotlib openpyxl

cd data && python generate_data.py       # 1) Sentetik veriyi üret
cd ../sql && python load_db.py           # 2) SQLite'a yükle
cd ../notebooks && python analiz.py      # 3) Temizle + analiz et + grafik üret
python excel_raporu.py                   # 4) Excel raporunu oluştur
```

## Varsayımlar ve Sınırlamalar

- `indirim_orani` eksik olan satışlarda indirim uygulanmadığı varsayılmıştır
  (gerçek bir projede bu varsayım iş birimiyle teyit edilirdi).
- Veri sentetik olduğu için bulgular gerçek pazar dinamiklerini yansıtmaz,
  amaç yöntemi (SQL + Python + Excel iş akışını) göstermektir.

## İletişim

Sorularınız için: *[email adresini buraya ekle]*
