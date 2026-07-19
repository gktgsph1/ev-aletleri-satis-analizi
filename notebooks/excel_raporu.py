"""
Temizlenmiş satış verisinden formüllü, biçimlendirilmiş bir Excel raporu üretir.
Sheet'ler: Özet, Ham Veri, Ürün Analizi, Bölge Analizi
"""
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, Reference

df = pd.read_csv("../outputs/temizlenmis_veri.csv")

wb = Workbook()

# ---------- Ortak stiller ----------
BASLIK_FONT = Font(name="Arial", size=14, bold=True, color="FFFFFF")
BASLIK_FILL = PatternFill(start_color="2C6E91", end_color="2C6E91", fill_type="solid")
KOLON_BASLIK_FONT = Font(name="Arial", size=10, bold=True, color="FFFFFF")
KOLON_BASLIK_FILL = PatternFill(start_color="4C9A6A", end_color="4C9A6A", fill_type="solid")
NORMAL_FONT = Font(name="Arial", size=10)
INCE_KENARLIK = Border(*(Side(style="thin", color="D9D9D9"),) * 4)


def kolon_baslik_yaz(sheet, row, headers, start_col=1):
    for i, h in enumerate(headers):
        c = sheet.cell(row=row, column=start_col + i, value=h)
        c.font = KOLON_BASLIK_FONT
        c.fill = KOLON_BASLIK_FILL
        c.alignment = Alignment(horizontal="center")
        c.border = INCE_KENARLIK


def genislik_ayarla(sheet, genislikler):
    for i, w in enumerate(genislikler, 1):
        sheet.column_dimensions[get_column_letter(i)].width = w


# ============================================================
# SHEET 1: ÖZET
# ============================================================
ws = wb.active
ws.title = "Özet"
ws.merge_cells("A1:D1")
ws["A1"] = "Ev Aletleri Satış Analizi - Yönetici Özeti (2024-2025)"
ws["A1"].font = BASLIK_FONT
ws["A1"].fill = BASLIK_FILL
ws["A1"].alignment = Alignment(horizontal="center", vertical="center")
ws.row_dimensions[1].height = 28

ws["A3"] = "Metrik"
ws["B3"] = "Değer"
kolon_baslik_yaz(ws, 3, ["Metrik", "Değer"])

metrikler = [
    ("Toplam Satır Sayısı (temiz veri)", "=COUNTA('Ham Veri'!A:A)-1"),
    ("Toplam Ciro (TL)", "=SUM('Ham Veri'!J:J)"),
    ("Ortalama Sepet Tutarı (TL)", "=AVERAGE('Ham Veri'!J:J)"),
    ("En Yüksek Tek Satış Tutarı (TL)", "=MAX('Ham Veri'!J:J)"),
]
for i, (etiket, formul) in enumerate(metrikler, start=4):
    ws.cell(row=i, column=1, value=etiket).font = NORMAL_FONT
    hucre = ws.cell(row=i, column=2, value=formul)
    hucre.font = NORMAL_FONT
    hucre.number_format = "#,##0"

ws["A9"] = "Not: Bu veri seti eğitim/portföy amaçlı üretilmiş SENTETİK bir veridir, gerçek şirket verisi değildir."
ws["A9"].font = Font(name="Arial", size=9, italic=True, color="808080")
ws.merge_cells("A9:F9")

genislik_ayarla(ws, [34, 16])

# ============================================================
# SHEET 2: HAM VERİ (temizlenmiş)
# ============================================================
ws2 = wb.create_sheet("Ham Veri")
kolonlar = list(df.columns)
kolon_baslik_yaz(ws2, 1, kolonlar)
for r, row in enumerate(df.itertuples(index=False), start=2):
    for c, deger in enumerate(row, start=1):
        hucre = ws2.cell(row=r, column=c, value=deger)
        hucre.font = NORMAL_FONT
        if kolonlar[c - 1] in ("birim_fiyat", "toplam_tutar"):
            hucre.number_format = "#,##0"
        if kolonlar[c - 1] == "indirim_orani":
            hucre.number_format = "0.0%"
ws2.freeze_panes = "A2"
genislik_ayarla(ws2, [10, 12, 18, 14, 16, 16, 6, 12, 12, 14, 6, 5, 9])

# ============================================================
# SHEET 3: ÜRÜN ANALİZİ (formüllerle - SUMIF)
# ============================================================
ws3 = wb.create_sheet("Ürün Analizi")
kolon_baslik_yaz(ws3, 1, ["Ürün", "Toplam Ciro (TL)", "Satış Adedi", "Ortalama Sepet (TL)"])

urunler_liste = sorted(df["urun"].unique())
son_satir = len(df) + 1  # Ham Veri sheet'indeki son satır no

for i, urun in enumerate(urunler_liste, start=2):
    ws3.cell(row=i, column=1, value=urun).font = NORMAL_FONT
    ws3.cell(row=i, column=2,
             value=f"=SUMIF('Ham Veri'!C:C,A{i},'Ham Veri'!J:J)").number_format = "#,##0"
    ws3.cell(row=i, column=3,
             value=f"=COUNTIF('Ham Veri'!C:C,A{i})").number_format = "#,##0"
    ws3.cell(row=i, column=4,
             value=f"=B{i}/C{i}").number_format = "#,##0"

# Basit bir bar chart ekleyelim
chart = BarChart()
chart.title = "Ürün Bazında Toplam Ciro"
chart.y_axis.title = "Ciro (TL)"
veri = Reference(ws3, min_col=2, min_row=1, max_row=len(urunler_liste) + 1)
kategoriler = Reference(ws3, min_col=1, min_row=2, max_row=len(urunler_liste) + 1)
chart.add_data(veri, titles_from_data=True)
chart.set_categories(kategoriler)
chart.width = 18
chart.height = 10
ws3.add_chart(chart, "F2")

genislik_ayarla(ws3, [20, 18, 14, 18])

# ============================================================
# SHEET 4: BÖLGE ANALİZİ (formüllerle - SUMIF)
# ============================================================
ws4 = wb.create_sheet("Bölge Analizi")
kolon_baslik_yaz(ws4, 1, ["Bölge", "Toplam Ciro (TL)", "Toplam İçindeki Pay"])

bolgeler_liste = sorted(df["bolge"].unique())
for i, bolge in enumerate(bolgeler_liste, start=2):
    ws4.cell(row=i, column=1, value=bolge).font = NORMAL_FONT
    ws4.cell(row=i, column=2,
             value=f"=SUMIF('Ham Veri'!E:E,A{i},'Ham Veri'!J:J)").number_format = "#,##0"

toplam_satir = len(bolgeler_liste) + 2
ws4.cell(row=toplam_satir, column=1, value="TOPLAM").font = Font(name="Arial", bold=True)
ws4.cell(row=toplam_satir, column=2,
         value=f"=SUM(B2:B{toplam_satir - 1})").number_format = "#,##0"
ws4.cell(row=toplam_satir, column=2).font = Font(name="Arial", bold=True)

for i in range(2, len(bolgeler_liste) + 2):
    ws4.cell(row=i, column=3,
              value=f"=B{i}/$B${toplam_satir}").number_format = "0.0%"

genislik_ayarla(ws4, [22, 18, 18])

wb.save("../outputs/ev_aletleri_satis_raporu.xlsx")
print("Excel raporu kaydedildi: outputs/ev_aletleri_satis_raporu.xlsx")
