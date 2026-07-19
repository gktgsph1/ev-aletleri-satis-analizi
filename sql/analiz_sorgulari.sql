-- ============================================================
-- Ev Aletleri Satış Analizi - SQL Sorguları
-- Veritabanı: satis.db (tablo: satislar)
-- ============================================================

-- 1) En çok ciro getiren 5 ürün
SELECT
    urun,
    COUNT(*)              AS satis_adedi,
    SUM(adet)              AS toplam_satilan_adet,
    ROUND(SUM(toplam_tutar), 0) AS toplam_ciro
FROM satislar
GROUP BY urun
ORDER BY toplam_ciro DESC
LIMIT 5;


-- 2) Aylık ciro trendi (2024 vs 2025 karşılaştırması için)
SELECT
    strftime('%Y-%m', tarih) AS yil_ay,
    ROUND(SUM(toplam_tutar), 0) AS aylik_ciro,
    COUNT(*)                     AS islem_sayisi
FROM satislar
GROUP BY yil_ay
ORDER BY yil_ay;


-- 3) Bölgeye göre performans + bölge payı (window function ile toplam içindeki %)
SELECT
    bolge,
    ROUND(SUM(toplam_tutar), 0) AS bolge_cirosu,
    ROUND(
        100.0 * SUM(toplam_tutar) / SUM(SUM(toplam_tutar)) OVER (), 1
    ) AS toplam_icindeki_pay_yuzde
FROM satislar
GROUP BY bolge
ORDER BY bolge_cirosu DESC;


-- 4) Bir önceki aya göre büyüme oranı (LAG window function)
WITH aylik AS (
    SELECT
        strftime('%Y-%m', tarih) AS yil_ay,
        SUM(toplam_tutar) AS ciro
    FROM satislar
    GROUP BY yil_ay
)
SELECT
    yil_ay,
    ROUND(ciro, 0) AS ciro,
    ROUND(
        100.0 * (ciro - LAG(ciro) OVER (ORDER BY yil_ay)) / LAG(ciro) OVER (ORDER BY yil_ay), 1
    ) AS onceki_aya_gore_degisim_yuzde
FROM aylik
ORDER BY yil_ay;


-- 5) Satış kanalına göre ortalama sepet tutarı ve indirim eğilimi
SELECT
    satis_kanali,
    COUNT(*)                          AS islem_sayisi,
    ROUND(AVG(toplam_tutar), 0)       AS ortalama_sepet_tutari,
    ROUND(AVG(indirim_orani) * 100, 1) AS ortalama_indirim_yuzde
FROM satislar
GROUP BY satis_kanali
ORDER BY ortalama_sepet_tutari DESC;


-- 6) Kategori bazında bölge kırılımı (pivot benzeri çapraz analiz)
SELECT
    kategori,
    bolge,
    ROUND(SUM(toplam_tutar), 0) AS ciro
FROM satislar
GROUP BY kategori, bolge
ORDER BY kategori, ciro DESC;


-- 7) Ürün bazında ciroya göre sıralama (RANK window function)
SELECT
    urun,
    ROUND(SUM(toplam_tutar), 0) AS ciro,
    RANK() OVER (ORDER BY SUM(toplam_tutar) DESC) AS ciro_siralamasi
FROM satislar
GROUP BY urun;
