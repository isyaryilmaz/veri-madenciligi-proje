"""
Proje sunumunu (PDF, 16:9 slayt) oluşturur.
Önce veri_madenciligi_projesi.py çalıştırılmalıdır; sayılar sonuclar/ozet.json'dan okunur.

Çalıştırma: python sunum_olustur.py
Çıktı     : Isyar_Yilmaz_Veri_Madenciligi_Sunum.pdf
"""

import json
import os

from reportlab.lib.colors import HexColor, white
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, Table, TableStyle

KLASOR = os.path.dirname(os.path.abspath(__file__))
GRAFIK = os.path.join(KLASOR, "grafikler")
CIKTI = os.path.join(KLASOR, "Isyar_Yilmaz_Veri_Madenciligi_Sunum.pdf")

AD = "İşyar Yılmaz"
NO = "02230201103"
DERS = "Veri Madenciliği Dersi Projesi"
TARIH = "Aralık 2026"

with open(os.path.join(KLASOR, "sonuclar", "ozet.json"), encoding="utf-8") as f:
    oz = json.load(f)

# ------------------------------------------------------------------ yazı tipi
# Türkçe karakterler için Windows'taki Arial kullanılır (yoksa DejaVu denenir).
ADAYLAR = [
    ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf"),
    ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
     "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
]
for normal, kalin in ADAYLAR:
    if os.path.exists(normal) and os.path.exists(kalin):
        pdfmetrics.registerFont(TTFont("Yazi", normal))
        pdfmetrics.registerFont(TTFont("Yazi-Kalin", kalin))
        break
else:
    raise SystemExit("Türkçe destekli bir TTF yazı tipi bulunamadı.")
pdfmetrics.registerFontFamily("Yazi", normal="Yazi", bold="Yazi-Kalin")

# ------------------------------------------------------------------ tasarım
G, Y = 960, 540                     # 16:9 slayt (pt)
KENAR = 48
LACIVERT = HexColor("#0e3d7e")
MAVI = HexColor("#257de0")
TURUNCU = HexColor("#f47230")
METIN = HexColor("#191919")
METIN2 = HexColor("#5c5c5c")
ACIK = HexColor("#eef4fc")
CIZGI = HexColor("#d9d9d9")

stil = ParagraphStyle("govde", fontName="Yazi", fontSize=15, leading=21, textColor=METIN,
                      alignment=TA_LEFT)
stil_kucuk = ParagraphStyle("kucuk", parent=stil, fontSize=12.5, leading=17)
stil_madde = ParagraphStyle("madde", parent=stil, leftIndent=18, bulletIndent=2,
                            spaceAfter=7)
stil_madde_k = ParagraphStyle("maddek", parent=stil_madde, fontSize=13, leading=18,
                              spaceAfter=5)

c = canvas.Canvas(CIKTI, pagesize=(G, Y))
c.setTitle("Meme Kanseri Teşhisinde Sınıflandırma Algoritmalarının Karşılaştırılması")
c.setAuthor(f"{AD} - {NO}")
c.setSubject(DERS)

sayfa_no = [0]


def buyuk(metin):
    """Türkçe kurallarına uygun büyük harf (i -> İ, ı -> I)."""
    return metin.replace("i", "İ").replace("ı", "I").upper()


def yuzde(x, basamak=1):
    return f"%{x * 100:.{basamak}f}".replace(".", ",")


def paragraf(metin, x, y_ust, genislik, st=stil):
    """Paragrafı üst kenarı y_ust olacak şekilde çizer, kapladığı yüksekliği döndürür."""
    p = Paragraph(metin, st)
    _, h = p.wrap(genislik, Y)
    p.drawOn(c, x, y_ust - h)
    return h


def maddeler(liste, x, y_ust, genislik, st=stil_madde):
    y = y_ust
    for m in liste:
        p = Paragraph(m, st, bulletText="•")
        _, h = p.wrap(genislik, Y)
        p.drawOn(c, x, y - h)
        y -= h + st.spaceAfter
    return y_ust - y


def resim(ad, x, y, w_max, h_max, hizala="orta"):
    """Grafiği oranını koruyarak kutuya sığdırır."""
    yol = os.path.join(GRAFIK, ad)
    img = ImageReader(yol)
    iw, ih = img.getSize()
    olcek = min(w_max / iw, h_max / ih)
    w, h = iw * olcek, ih * olcek
    dx = (w_max - w) / 2 if hizala == "orta" else 0
    c.drawImage(img, x + dx, y + (h_max - h) / 2, w, h)
    return w, h


def slayt(baslik_metni, ust_etiket=None):
    """Standart içerik slaytının başlık ve alt bilgisini çizer."""
    if sayfa_no[0]:
        c.showPage()
    sayfa_no[0] += 1
    c.setFillColor(white)
    c.rect(0, 0, G, Y, fill=1, stroke=0)
    c.setFillColor(MAVI)
    c.rect(0, Y - 6, G, 6, fill=1, stroke=0)
    if ust_etiket:
        c.setFont("Yazi-Kalin", 10.5)
        c.setFillColor(MAVI)
        c.drawString(KENAR, Y - 40, buyuk(ust_etiket))
    c.setFont("Yazi-Kalin", 26)
    c.setFillColor(LACIVERT)
    c.drawString(KENAR, Y - 72, baslik_metni)
    # alt bilgi
    c.setStrokeColor(CIZGI)
    c.setLineWidth(0.6)
    c.line(KENAR, 34, G - KENAR, 34)
    c.setFont("Yazi", 9.5)
    c.setFillColor(METIN2)
    c.drawString(KENAR, 20, f"{AD}  ·  {NO}  ·  {DERS}")
    c.drawRightString(G - KENAR, 20, str(sayfa_no[0]))


def kutu(x, y, w, h, renk=ACIK):
    c.setFillColor(renk)
    c.roundRect(x, y, w, h, 8, fill=1, stroke=0)


def sayi_karti(x, y, w, h, deger, etiket, renk=LACIVERT):
    kutu(x, y, w, h)
    c.setFillColor(renk)
    c.setFont("Yazi-Kalin", 30)
    c.drawString(x + 16, y + h - 44, deger)
    c.setFillColor(METIN2)
    c.setFont("Yazi", 12)
    c.drawString(x + 16, y + 16, etiket)


def tablo(veri, x, y_ust, sutun_gen, vurgu_satir=None, yazi=11.5):
    t = Table(veri, colWidths=sutun_gen, rowHeights=24)
    st = [
        ("FONT", (0, 0), (-1, 0), "Yazi-Kalin", yazi),
        ("FONT", (0, 1), (-1, -1), "Yazi", yazi),
        ("TEXTCOLOR", (0, 0), (-1, 0), white),
        ("BACKGROUND", (0, 0), (-1, 0), LACIVERT),
        ("TEXTCOLOR", (0, 1), (-1, -1), METIN),
        ("ALIGN", (1, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LINEBELOW", (0, 1), (-1, -1), 0.5, CIZGI),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
    ]
    if vurgu_satir is not None:
        st += [("BACKGROUND", (0, vurgu_satir), (-1, vurgu_satir), ACIK),
               ("FONT", (0, vurgu_satir), (-1, vurgu_satir), "Yazi-Kalin", yazi)]
    t.setStyle(TableStyle(st))
    w, h = t.wrap(0, 0)
    t.drawOn(c, x, y_ust - h)
    return h


# ====================================================================== 1. KAPAK
sayfa_no[0] = 1
c.setFillColor(LACIVERT)
c.rect(0, 0, G, Y, fill=1, stroke=0)
c.setFillColor(MAVI)
c.rect(0, 0, 14, Y, fill=1, stroke=0)
c.setFillColor(HexColor("#9dc8f7"))
c.setFont("Yazi-Kalin", 13)
c.drawString(70, 420, buyuk(DERS))
baslik_stil = ParagraphStyle("kapak", fontName="Yazi-Kalin", fontSize=38, leading=46,
                             textColor=white)
paragraf("Meme Kanseri Teşhisinde Sınıflandırma Algoritmalarının Karşılaştırılması",
         70, 405, 780, baslik_stil)
alt_stil = ParagraphStyle("kapakalt", fontName="Yazi", fontSize=17, leading=24,
                          textColor=HexColor("#cce3fd"))
paragraf("Wisconsin Teşhis Veri Seti üzerinde 7 algoritma, çapraz doğrulama, "
         "hiperparametre optimizasyonu ve karar eşiği analizi", 70, 262, 760, alt_stil)
c.setStrokeColor(HexColor("#519ced"))
c.setLineWidth(1)
c.line(70, 150, 420, 150)
c.setFillColor(white)
c.setFont("Yazi-Kalin", 20)
c.drawString(70, 118, AD)
c.setFont("Yazi", 15)
c.setFillColor(HexColor("#cce3fd"))
c.drawString(70, 94, f"Öğrenci No: {NO}")
c.drawString(70, 72, TARIH)

# ====================================================================== 2. AMAÇ
slayt("Problem ve projenin amacı", "Giriş")
paragraf("Meme kanseri, kadınlarda en sık görülen kanser türüdür. İnce iğne aspirasyonu "
         "ile alınan hücre görüntülerinden ölçülen özellikler, tümörün <b>kötü huylu (malign)</b> "
         "ya da <b>iyi huylu (benign)</b> olduğunu ayırt etmede kullanılabilir.",
         KENAR, Y - 100, 520)
maddeler([
    "<b>Soru:</b> Hücre çekirdeği ölçümlerinden tümörün türü otomatik olarak tahmin edilebilir mi?",
    "<b>Amaç:</b> Farklı sınıflandırma algoritmalarını aynı koşullarda karşılaştırıp en "
    "güvenilir modeli seçmek.",
    "<b>Özel hedef:</b> Tıpta bir kanseri kaçırmak (yanlış negatif) en pahalı hatadır. "
    "Bu yüzden doğruluğun yanında <b>duyarlılığa</b> da odaklandık.",
], KENAR, Y - 195, 520)
kutu(610, 230, 302, 210)
c.setFillColor(LACIVERT)
c.setFont("Yazi-Kalin", 15)
c.drawString(630, 410, "Veri madenciliği görevi")
maddeler([
    "Tür: <b>Denetimli öğrenme</b>",
    "Görev: <b>İkili sınıflandırma</b>",
    "Girdi: 30 sayısal özellik",
    "Çıktı: Malign / Benign",
    "Araçlar: Python, pandas, scikit-learn, matplotlib",
    "Süreç modeli: CRISP-DM",
], 630, 392, 265, stil_madde_k)

# ====================================================================== 3. VERİ SETİ
slayt("Veri seti: Wisconsin Diagnostic Breast Cancer", "Veriyi tanıma")
kw, kh, ky = 190, 80, 360
sayi_karti(KENAR, ky, kw, kh, str(oz["gozlem"]), "hasta (gözlem)")
sayi_karti(KENAR + kw + 14, ky, kw, kh, str(oz["ozellik"]), "sayısal özellik")
sayi_karti(KENAR, ky - kh - 14, kw, kh, str(oz["eksik_deger"]), "eksik değer")
sayi_karti(KENAR + kw + 14, ky - kh - 14, kw, kh, "2", "sınıf")
paragraf("Her hücre çekirdeği için 10 temel ölçüm (yarıçap, doku, çevre, alan, düzgünlük, "
         "kompaktlık, içbükeylik, içbükey nokta, simetri, fraktal boyut) üç şekilde verilmiş: "
         "<b>ortalama</b>, <b>standart hata</b> ve <b>en kötü</b> değer → 10 × 3 = 30 özellik.",
         KENAR, 245, 400, stil_kucuk)
resim("01_sinif_dagilimi.png", 490, 70, 420, 370)

# ====================================================================== 4. YÖNTEM
slayt("İzlediğimiz yol (CRISP-DM)", "Yöntem")
adimlar = [
    ("1", "Veriyi tanıma", "İstatistikler, sınıf dağılımı, korelasyon"),
    ("2", "Veri hazırlama", "Eksik değer kontrolü, %80/%20 tabakalı ayrım, ölçekleme"),
    ("3", "Boyut indirgeme", "PCA ile görselleştirme ve varyans analizi"),
    ("4", "Modelleme", "7 algoritma, 5 katlı çapraz doğrulama"),
    ("5", "Optimizasyon", "GridSearchCV ile hiperparametre arama"),
    ("6", "Değerlendirme", "Doğruluk, kesinlik, duyarlılık, F1, ROC-AUC"),
    ("7", "Karar eşiği", "Kaçırılan kanser vakalarını azaltma"),
    ("8", "Yorumlama", "Özellik önemleri ve sonuçlar"),
]
bw, bh, bosluk = 199, 125, 16
for i, (n, ad, acik) in enumerate(adimlar):
    sut, sat = i % 4, i // 4
    x = KENAR + sut * (bw + bosluk)
    y = 300 - sat * (bh + 22)
    kutu(x, y, bw, bh)
    c.setFillColor(MAVI)
    c.circle(x + 26, y + bh - 26, 14, fill=1, stroke=0)
    c.setFillColor(white)
    c.setFont("Yazi-Kalin", 13)
    c.drawCentredString(x + 26, y + bh - 30.5, n)
    c.setFillColor(LACIVERT)
    c.setFont("Yazi-Kalin", 15)
    c.drawString(x + 48, y + bh - 31, ad)
    paragraf(acik, x + 16, y + bh - 58, bw - 32, stil_kucuk)
    if sut < 3:
        c.setFillColor(METIN2)
        ax, ay = x + bw + 3, y + bh / 2
        p = c.beginPath()
        p.moveTo(ax, ay + 5); p.lineTo(ax + 9, ay); p.lineTo(ax, ay - 5); p.close()
        c.drawPath(p, fill=1, stroke=0)
c.setFillColor(METIN2)
c.setFont("Yazi", 11.5)
c.drawString(KENAR, 105, "Ölçekleme her modelde Pipeline içinde yapıldı: ölçekleyici yalnızca "
             "eğitim katlarında öğrenir, böylece test verisinden bilgi sızmaz.")

# ====================================================================== 5. KORELASYON
slayt("Keşifsel analiz: özellikler arası korelasyon", "Veriyi tanıma")
resim("02_korelasyon_isi_haritasi.png", KENAR - 10, 46, 470, 410)
k5 = list(oz["hedef_kor_ilk5"].items())
paragraf("<b>Bulgular</b>", 540, Y - 110, 380)
maddeler([
    "<b>radius, perimeter</b> ve <b>area</b> neredeyse aynı bilgiyi taşıyor "
    "(r ≈ 0,99). Bu, <b>çoklu doğrusallık</b> demek.",
    "İçbükeylik ölçümleri (concavity, concave points) de birbiriyle güçlü ilişkili.",
    "Tanı ile en ilişkili özellikler:<br/>" +
    "<br/>".join(f"{ad}: <b>{v:.2f}</b>".replace(".", ",") for ad, v in k5[:4]),
    "Fraktal boyut ve simetri tanıyla zayıf ilişkili.",
], 540, Y - 140, 375, stil_madde_k)

# ====================================================================== 6. AYIRT EDİCİ
slayt("Hangi özellikler sınıfları ayırıyor?", "Veriyi tanıma")
resim("03_ayirt_edici_ozellikler.png", KENAR, 180, G - 2 * KENAR, 275)
maddeler([
    "Malign tümörlerde hücreler <b>daha büyük</b> (yarıçap, çevre) ve sınırları <b>daha "
    "girintili</b> (içbükey nokta sayısı yüksek).",
    "Dağılımlar büyük ölçüde ayrışıyor, ama arada bir <b>örtüşme bölgesi</b> var. "
    "Tek bir özellik yeterli değil; modellerin işi bu bölgedeki hastaları doğru ayırmak.",
], KENAR, 160, G - 2 * KENAR)

# ====================================================================== 7. PCA
slayt("Boyut indirgeme: Temel Bileşen Analizi (PCA)", "Veri hazırlama")
resim("04_pca.png", KENAR, 185, G - 2 * KENAR, 255)
maddeler([
    f"30 özellik 2 bileşene indirildiğinde bile toplam varyansın "
    f"<b>{yuzde(oz['pca_2_varyans'])}</b> kadarı korunuyor ve iki sınıf görsel olarak büyük ölçüde ayrışıyor.",
    f"Varyansın %95'ini açıklamak için <b>{oz['pca_95_bilesen']} bileşen</b> yeterli. Bu, "
    "özelliklerin önemli kısmının tekrarlı bilgi taşıdığını doğruluyor.",
], KENAR, 170, G - 2 * KENAR)

# ====================================================================== 8. ALGORİTMALAR
slayt("Karşılaştırdığımız 7 sınıflandırma algoritması", "Modelleme")
alg = [
    ("Lojistik Regresyon", "Doğrusal karar sınırı, olasılık üretir; yorumlaması kolay."),
    ("K-En Yakın Komşu", "Yeni hastayı en benzer k hastanın çoğunluğuna göre sınıflar."),
    ("Karar Ağacı", "Eğer–ise kurallarıyla veriyi böler; aşırı öğrenmeye yatkın."),
    ("Rastgele Orman", "Çok sayıda ağacın oylaması; varyansı düşürür."),
    ("Destek Vektör Makinesi", "Sınıflar arası marjini en büyükleyen sınırı bulur (çekirdek hilesi)."),
    ("Naive Bayes", "Özelliklerin bağımsız olduğunu varsayan olasılıksal model."),
    ("Gradient Boosting", "Ağaçları sırayla, öncekinin hatalarını düzeltecek şekilde ekler."),
]
for i, (ad, acik) in enumerate(alg):
    sut, sat = i % 2, i // 2
    x = KENAR + sut * 438
    y = Y - 172 - sat * 86
    kutu(x, y, 424, 72)
    c.setFillColor(LACIVERT)
    c.setFont("Yazi-Kalin", 15)
    c.drawString(x + 16, y + 47, ad)
    paragraf(acik, x + 16, y + 38, 395, stil_kucuk)
c.setFillColor(METIN2)
c.setFont("Yazi", 11.5)
c.drawString(KENAR + 438 + 16, Y - 172 - 3 * 86 + 40,
             "Tüm modeller aynı eğitim/test ayrımı ve")
c.drawString(KENAR + 438 + 16, Y - 172 - 3 * 86 + 22,
             "aynı 5 katlı çapraz doğrulama ile değerlendirildi.")

# ====================================================================== 9. SONUÇ TABLOSU
slayt("Model karşılaştırma sonuçları", "Değerlendirme")
satirlar = [["Model", "CV doğruluk", "Test doğr.", "Duyarlılık", "F1", "AUC"]]
for m in oz["modeller"]:
    satirlar.append([m["Model"], yuzde(m["CV Doğruluk"]), yuzde(m["Test Doğruluk"]),
                     yuzde(m["Duyarlılık"]), yuzde(m["F1"]), f"{m['ROC-AUC']:.3f}".replace(".", ",")])
h = tablo(satirlar, KENAR, Y - 100, [170, 92, 84, 86, 68, 64], vurgu_satir=1, yazi=12)
kutu(640, Y - 100 - h - 40, 272, h + 40)
c.setFillColor(LACIVERT)
c.setFont("Yazi-Kalin", 15)
c.drawString(656, Y - 126, "Öne çıkanlar")
maddeler([
    "<b>SVM</b> ve <b>Rastgele Orman</b> testte en yüksek F1 skoruna ulaştı.",
    "SVM çapraz doğrulamada en <b>kararlı</b> model (std = %0,5).",
    "Basit <b>Lojistik Regresyon</b> çok yakın: veri neredeyse doğrusal ayrılabilir.",
    "<b>Karar Ağacı</b> en zayıf ve en değişken model.",
], 656, Y - 138, 245, stil_madde_k)
paragraf("<b>Metrikler:</b> Doğruluk = doğru tahmin oranı · Kesinlik = \"malign\" dediklerimizin "
         "ne kadarı gerçekten malign · Duyarlılık = gerçek malignlerin ne kadarını yakaladık · "
         "F1 = kesinlik ve duyarlılığın harmonik ortalaması · AUC = ROC eğrisi altındaki alan.",
         KENAR, Y - 100 - h - 66, G - 2 * KENAR, stil_kucuk)

# ====================================================================== 10. ROC
slayt("ROC eğrileri", "Değerlendirme")
resim("06_roc_egrileri.png", KENAR, 46, 470, 410)
paragraf("<b>Nasıl okunur?</b>", 560, Y - 110, 360)
maddeler([
    "ROC eğrisi, farklı eşiklerde doğru pozitif oranı ile yanlış pozitif oranını gösterir.",
    "Eğri sol üst köşeye ne kadar yakınsa model o kadar iyi. <b>AUC = 1</b> mükemmel, "
    "<b>0,5</b> yazı-tura.",
    "Karar Ağacı dışındaki tüm modellerin AUC değeri <b>0,98</b>'in üzerinde. "
    "Modeller sınıfları sıralamada çok başarılı.",
    "Lojistik Regresyon en yüksek AUC'ye (<b>0,996</b>) sahip.",
], 560, Y - 140, 355, stil_madde_k)

# ====================================================================== 11. HİPERPARAMETRE
slayt("Hiperparametre optimizasyonu (GridSearchCV)", "Optimizasyon")
satirlar = [["Model", "En iyi parametreler", "CV F1", "Test F1", "Test doğr."]]
for m in oz["ayarli_modeller"]:
    p = ", ".join(f"{k}={v}" for k, v in m["En iyi parametreler"].items())
    satirlar.append([m["Model"], p, yuzde(m["CV F1"]), yuzde(m["F1"]), yuzde(m["Test Doğruluk"])])
h = tablo(satirlar, KENAR, Y - 100, [170, 390, 90, 90, 100], vurgu_satir=1)
maddeler([
    "Her model için olası parametre kombinasyonları 5 katlı çapraz doğrulama ile denendi; "
    "seçim ölçütü <b>F1</b> skoru oldu.",
    f"Nihai model, eğitim verisindeki en yüksek CV-F1 skoruna göre seçildi: "
    f"<b>{oz['nihai_model'].replace('Mak.', 'Makinesi')}</b> (C=10, RBF çekirdek).",
    "<b>Önemli gözlem:</b> Ayarlama test performansını belirgin şekilde artırmadı. "
    "Varsayılan parametreler bu veri setinde zaten iyi çalışıyor. 114 hastalık test setinde "
    "tek bir hasta bile yaklaşık %1 fark yaratıyor.",
    "Model seçimi test setine bakılarak <b>değil</b>, çapraz doğrulama skoruna göre yapıldı. "
    "Böylece test seti gerçekten \"görülmemiş veri\" olarak kaldı.",
], KENAR, Y - 120 - h, G - 2 * KENAR, stil_madde_k)

# ====================================================================== 12. KARIŞIKLIK
slayt("Nihai model: karışıklık matrisi", "Değerlendirme")
resim("07_karisiklik_matrisi.png", KENAR, 50, 400, 400)
kar = oz["karisiklik"]
kx = 500
sayi_karti(kx, 350, 200, 86, yuzde(oz["nihai_dogruluk"]), "doğruluk")
sayi_karti(kx + 214, 350, 200, 86, yuzde(oz["nihai_kesinlik"]), "kesinlik")
sayi_karti(kx, 250, 200, 86, yuzde(oz["nihai_duyarlilik"]), "duyarlılık", TURUNCU)
sayi_karti(kx + 214, 250, 200, 86, f"{oz['nihai_auc']:.3f}".replace(".", ","), "ROC-AUC")
maddeler([
    f"114 test hastasından <b>{kar['TN'] + kar['TP']}</b>'i doğru sınıflandırıldı.",
    f"Model hiç <b>yanlış alarm</b> vermedi (FP = {kar['FP']}).",
    f"Ancak <b>{kar['FN']} malign tümör kaçırıldı</b> (FN). Tıbbi açıdan asıl risk bu.",
], kx, 225, 414, stil_madde_k)

# ====================================================================== 13. EŞİK
es = oz["esik_analizi"]
slayt("Karar eşiğini değiştirerek kaçırılan vakaları azaltmak", "İyileştirme")
resim("09_esik_analizi.png", KENAR, 150, 520, 300)
satirlar = [["", "Eşik 0,50", f"Eşik {es['esik']:.2f}".replace(".", ",")],
            ["Kaçırılan malign (FN)", str(kar["FN"]), str(es["FN"])],
            ["Gereksiz alarm (FP)", str(kar["FP"]), str(es["FP"])],
            ["Duyarlılık", yuzde(oz["nihai_duyarlilik"]), yuzde(es["duyarlilik"])],
            ["Kesinlik", yuzde(oz["nihai_kesinlik"]), yuzde(es["kesinlik"])],
            ["Doğruluk", yuzde(oz["nihai_dogruluk"]), yuzde(es["dogruluk"])]]
tablo(satirlar, 600, Y - 110, [150, 80, 80])
esik_str = f"{es['esik']:.2f}".replace(".", ",")
paragraf("Model, malign olasılığı 0,50'yi geçince \"kanser\" der. Eşiği <b>eğitim verisindeki "
         "çapraz doğrulama</b> ile, duyarlılık ≥ %98 olacak şekilde "
         f"<b>{esik_str}</b>'e düşürdük.",
         KENAR, 140, 520, stil_kucuk)
paragraf(f"<b>Sonuç:</b> Kaçırılan kanser {kar['FN']} → <b>{es['FN']}</b>. Bunun bedeli "
         f"{es['FP']} sağlıklı kişinin ek tetkike yönlendirilmesi. Tarama için kabul edilebilir "
         "bir takas.", 600, Y - 290, 315, stil_kucuk)

# ====================================================================== 14. ÖNEM
slayt("Model neye bakıyor? Özellik önemleri", "Yorumlama")
resim("08_ozellik_onemleri.png", KENAR, 50, 520, 400)
maddeler([
    "Rastgele Orman'a göre en belirleyici özellikler <b>worst perimeter</b>, <b>worst area</b> "
    "ve <b>worst concave points</b>.",
    "İlk 5 özellik, toplam önemin yaklaşık <b>%" +
    f"{sum(oz['onem_ilk5'].values()) * 100:.0f}</b> kadarını oluşturuyor.",
    "\"En kötü\" (worst) ölçümler öne çıkıyor: en anormal hücre tanı için en "
    "bilgilendirici olan.",
    "Bulgular korelasyon analiziyle tutarlı. Bu tutarlılık modele duyulan güveni artırıyor.",
], 600, Y - 110, 315, stil_madde_k)

# ====================================================================== 15. NE YAPTIK
slayt("Ne yaptık?", "Özet")
yaptik = [
    ("Veriyi tanıdık", "569 hasta, 30 özellik; eksik veri yok, sınıflar dengesiz (%63 / %37)."),
    ("Keşifsel analiz yaptık", "Korelasyon ısı haritası ve histogramlarla ayırt edici özellikleri bulduk."),
    ("Boyut indirgedik", "PCA ile 30 boyutu 2'ye indirip veriyi görselleştirdik; 10 bileşen %95 varyans."),
    ("7 model kurduk", "Hepsini aynı Pipeline ve 5 katlı tabakalı çapraz doğrulama ile karşılaştırdık."),
    ("Optimize ettik", "GridSearchCV ile SVM, Lojistik Regresyon ve Rastgele Orman'ı ayarladık."),
    ("Eşiği ayarladık", f"Kaçırılan malign tümörleri {kar['FN']}'ten {es['FN']}'e düşürdük."),
    ("Yorumladık", "Özellik önemleriyle modelin kararlarını açıkladık."),
]
for i, (b, a) in enumerate(yaptik):
    y = Y - 125 - i * 52
    c.setFillColor(MAVI)
    c.circle(KENAR + 12, y + 6, 12, fill=1, stroke=0)
    c.setFillColor(white)
    c.setFont("Yazi-Kalin", 12)
    c.drawCentredString(KENAR + 12, y + 2, str(i + 1))
    c.setFillColor(LACIVERT)
    c.setFont("Yazi-Kalin", 15)
    c.drawString(KENAR + 36, y + 1, b)
    c.setFillColor(METIN)
    c.setFont("Yazi", 13.5)
    c.drawString(KENAR + 250, y + 1, a)

# ====================================================================== 16. NE ÖĞRENDİK
slayt("Ne öğrendik?", "Kazanımlar")
ogrendik = [
    ("Doğruluk tek başına yetmez",
     "Tıpta yanlış negatif ile yanlış pozitifin maliyeti farklıdır. Duyarlılık, kesinlik ve F1 "
     "birlikte değerlendirilmeli."),
    ("Veri sızıntısına dikkat",
     "Ölçekleme Pipeline içinde, model ve eşik seçimi yalnızca eğitim verisi üzerinde "
     "yapılmalı. Aksi halde sonuçlar olduğundan iyi görünür."),
    ("Basit model çoğu zaman yeterli",
     "Lojistik Regresyon, karmaşık topluluk modelleriyle neredeyse aynı başarıyı gösterdi."),
    ("Çapraz doğrulama güven verir",
     "Tek bir test bölmesi şansa bağlıdır. CV ortalaması ve standart sapması modelin "
     "kararlılığını gösterir."),
    ("Ayarlama mucize değil",
     "Hiperparametre optimizasyonu bu veride sınırlı fayda sağladı. Veriyi anlamak daha "
     "fazla kazandırdı."),
    ("Eşik bir iş kararıdır",
     "0,50 eşiği bir kural değil. Problemin hata maliyetine göre seçilmeli."),
]
for i, (b, a) in enumerate(ogrendik):
    sut, sat = i % 2, i // 2
    x = KENAR + sut * 438
    y = Y - 200 - sat * 112
    kutu(x, y, 424, 98)
    c.setFillColor(TURUNCU if i == 0 else MAVI)
    c.rect(x, y, 5, 98, fill=1, stroke=0)
    c.setFillColor(LACIVERT)
    c.setFont("Yazi-Kalin", 15)
    c.drawString(x + 20, y + 72, b)
    paragraf(a, x + 20, y + 62, 390, stil_kucuk)

# ====================================================================== 17. SONUÇ
slayt("Sonuç ve gelecek çalışmalar", "Kapanış")
auc_str = f"{oz['nihai_auc']:.3f}".replace(".", ",")
kutu(KENAR, 285, 420, 165)
c.setFillColor(LACIVERT)
c.setFont("Yazi-Kalin", 16)
c.drawString(KENAR + 20, 420, "Sonuç")
paragraf(f"Destek Vektör Makinesi ile test setinde <b>{yuzde(oz['nihai_dogruluk'])}</b> doğruluk "
         f"ve <b>{auc_str}</b> AUC elde edildi. Karar eşiği ayarıyla duyarlılık "
         f"<b>{yuzde(es['duyarlilik'])}</b> seviyesine çıkarıldı. Hücre ölçümleri, "
         "tümör türünü ayırt etmek için güçlü bir bilgi kaynağıdır.",
         KENAR + 20, 405, 380, stil)
paragraf("<b>Gelecekte neler yapılabilir?</b>", 510, Y - 100, 400)
maddeler([
    "Daha büyük ve farklı hastanelerden toplanmış verilerle modeli doğrulamak",
    "Korelasyonlu özellikleri eleyerek daha sade bir model kurmak",
    "SHAP gibi yöntemlerle her hastanın tahminini tek tek açıklamak",
    "XGBoost, LightGBM veya yapay sinir ağlarını denemek",
    "Model bir karar destek aracıdır, hekimin yerini almaz",
], 510, Y - 130, 400, stil_madde_k)
c.setFillColor(METIN2)
c.setFont("Yazi", 11)
c.drawString(KENAR, 240, "Kaynak: Wolberg, W.H., Street, W.N., Mangasarian, O.L. (1995). "
             "Breast Cancer Wisconsin (Diagnostic). UCI Machine Learning Repository.")
c.drawString(KENAR, 222, "Kod: veri_madenciligi_projesi.py  ·  Kütüphaneler: scikit-learn, "
             "pandas, numpy, matplotlib, reportlab")

# ====================================================================== 18. TEŞEKKÜR
c.showPage()
sayfa_no[0] += 1
c.setFillColor(LACIVERT)
c.rect(0, 0, G, Y, fill=1, stroke=0)
c.setFillColor(MAVI)
c.rect(0, 0, 14, Y, fill=1, stroke=0)
c.setFillColor(white)
c.setFont("Yazi-Kalin", 52)
c.drawString(70, 300, "Teşekkürler")
c.setFont("Yazi", 22)
c.setFillColor(HexColor("#cce3fd"))
c.drawString(70, 255, "Sorularınız?")
c.setStrokeColor(HexColor("#519ced"))
c.line(70, 150, 420, 150)
c.setFillColor(white)
c.setFont("Yazi-Kalin", 20)
c.drawString(70, 118, AD)
c.setFont("Yazi", 15)
c.setFillColor(HexColor("#cce3fd"))
c.drawString(70, 94, f"Öğrenci No: {NO}")

c.save()
print(f"Sunum oluşturuldu: {CIKTI} ({sayfa_no[0]} slayt)")
