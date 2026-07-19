# Ev Aletleri Satış Analizi

SQL, Python ve Excel kullanarak yaptığım bir satış verisi analizi projesi. Amaç, uçtan uca bir analiz sürecini (veri temizleme → SQL ile sorgulama → Python ile görselleştirme → Excel raporu) göstermek.

Kullandığım veri seti sentetik — gerçek bir şirket verisi değil, `data/generate_data.py` ile kendim ürettim. Mevsimsellik ve kampanya etkisi gibi gerçekçi paternler bilinçli olarak eklendi (örneğin klima yazın, beyaz eşya Kasım/Ağustos kampanyalarında daha çok satıyor).

## Ne sorulara cevap arıyorum

- Hangi ürün en çok ciro getiriyor?
- Satışlarda mevsimsellik ve kampanya etkisi ne kadar görünür?
- Hangi bölge ve satış kanalı öne çıkıyor?
- 2024'ten 2025'e ciro nasıl değişti?

## Kullandığım araçlar

- **SQL (SQLite):** GROUP BY, window function'lar (RANK, LAG) ile sorgular
- **Python (pandas, matplotlib):** veri temizleme ve görselleştirme
- **Excel (openpyxl):** formüllü, 4 sekmeli bir özet rapor

## Bulduğum bazı şeyler

- En çok ciro getiren ürün buzdolabı (~58,7M TL, 2 yıllık toplam)
- Marmara bölgesi tek başına toplam cironun yaklaşık %30'unu oluşturuyor
- Ağustos ve Kasım aylarında ciro belirgin şekilde sıçrıyor — kampanya dönemleriyle örtüşüyor
- Ham veride 5 tekrarlanan kayıt ve 132 eksik değer vardı, bunları `notebooks/analiz.py` içinde temizledim

## Örnek görsel

![Aylık Ciro Trendi](outputs/aylik_ciro_trendi.png)

## Klasör yapısı

```
ev-aletleri-satis-analizi/
├── data/
│   ├── generate_data.py      # sentetik veri üretici
│   └── satis_verisi.csv
├── sql/
│   ├── load_db.py            # CSV -> SQLite
│   └── analiz_sorgulari.sql
├── notebooks/
│   ├── analiz.py             # temizleme + görselleştirme
│   └── excel_raporu.py
├── outputs/
│   ├── *.png
│   └── ev_aletleri_satis_raporu.xlsx
└── README.md
```

## Çalıştırmak için

```bash
pip install pandas numpy matplotlib openpyxl

cd data && python generate_data.py
cd ../sql && python load_db.py
cd ../notebooks && python analiz.py
python excel_raporu.py
```

## Notlar

- İndirim oranı eksik olan satışlarda indirim uygulanmadığını varsaydım — gerçek bir projede bunu iş birimiyle teyit ederdim.
- Veri sentetik olduğu için bulgular gerçek pazar verisini yansıtmıyor, buradaki amaç yöntemi göstermek.
