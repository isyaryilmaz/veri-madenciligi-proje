# Veri Madenciliği Projesi
## Meme Kanseri Teşhisinde Sınıflandırma Algoritmalarının Karşılaştırılması

**Hazırlayan:** İşyar Yılmaz — **Öğrenci No:** 02230201103

Wisconsin Diagnostic Breast Cancer veri seti (569 hasta, 30 özellik) üzerinde
7 sınıflandırma algoritması karşılaştırılmış, en iyi model hiperparametre
optimizasyonu ve karar eşiği analiziyle iyileştirilmiştir.

### Çalıştırma
```
pip install -r requirements.txt
python veri_madenciligi_projesi.py   # analiz -> grafikler/ ve sonuclar/
python sunum_olustur.py              # sunum -> Isyar_Yilmaz_Veri_Madenciligi_Sunum.pdf
```

### Dosyalar
| Dosya / Klasör | İçerik |
|---|---|
| `veri_madenciligi_projesi.py` | Tüm analiz: EDA, PCA, 7 model, GridSearchCV, eşik analizi |
| `sunum_olustur.py` | Sonuçlardan 18 slaytlık PDF sunumu üretir |
| `grafikler/` | 9 grafik (PNG) |
| `sonuclar/` | Model karşılaştırma tabloları (CSV), özet (JSON), konsol çıktısı |
| `Isyar_Yilmaz_Veri_Madenciligi_Sunum.pdf` | Sunum |
