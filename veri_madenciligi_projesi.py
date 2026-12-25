"""
VERİ MADENCİLİĞİ PROJESİ
Meme Kanseri Teşhisinde Sınıflandırma Algoritmalarının Karşılaştırılması

Hazırlayan : İşyar Yılmaz
Öğrenci No : 02230201103

Veri seti  : Wisconsin Diagnostic Breast Cancer (WDBC) - scikit-learn içinde hazır gelir.
             569 hasta, 30 sayısal özellik (hücre çekirdeği ölçümleri), 2 sınıf.
Amaç       : Bir tümörün kötü huylu (malign) mu iyi huylu (benign) mu olduğunu
             hücre ölçümlerinden tahmin eden en iyi modeli bulmak.

Adımlar (CRISP-DM):
  1. Veriyi tanıma        -> keşifsel veri analizi (EDA)
  2. Veri hazırlama       -> eksik değer kontrolü, ölçekleme, eğitim/test ayrımı
  3. Boyut indirgeme      -> PCA ile görselleştirme
  4. Modelleme            -> 7 farklı sınıflandırma algoritması
  5. Değerlendirme        -> çapraz doğrulama, doğruluk, kesinlik, duyarlılık, F1, ROC-AUC
  6. İyileştirme          -> GridSearchCV ile hiperparametre optimizasyonu
  7. Yorumlama            -> özellik önemleri, karışıklık matrisi

Çalıştırma: python veri_madenciligi_projesi.py
Çıktılar  : grafikler/ (PNG) ve sonuclar/ (CSV + JSON)
"""

import json
import os
import warnings

import matplotlib
matplotlib.use("Agg")  # ekran açmadan dosyaya çizim
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np
import pandas as pd

from sklearn.datasets import load_breast_cancer
from sklearn.decomposition import PCA
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score,
                             precision_recall_curve, precision_score, recall_score, roc_auc_score,
                             roc_curve)
from sklearn.model_selection import (GridSearchCV, StratifiedKFold,
                                     cross_val_predict, cross_val_score,
                                     train_test_split)
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

warnings.filterwarnings("ignore")

RASTGELE = 42  # tekrarlanabilir sonuçlar için sabit tohum
KLASOR = os.path.dirname(os.path.abspath(__file__))
GRAFIK = os.path.join(KLASOR, "grafikler")
SONUC = os.path.join(KLASOR, "sonuclar")
os.makedirs(GRAFIK, exist_ok=True)
os.makedirs(SONUC, exist_ok=True)

# ---------------------------------------------------------------- görsel stil
# Kategorik renkler sabit sırayla kullanılır (renk körlüğüne uygun palet).
RENK = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2"]
SINIF_RENK = {"Benign": RENK[0], "Malign": RENK[1]}
METIN, METIN2, IZGARA = "#191919", "#666666", "#e6e6e6"
# Iraksak renk haritası: mavi <-> gri <-> kırmızı (korelasyon için)
IRAKSAK = LinearSegmentedColormap.from_list("iraksak", ["#1757ac", "#efefef", "#c93536"])
# Sıralı renk haritası: tek renk (mavi), açıktan koyuya
SIRALI = LinearSegmentedColormap.from_list("sirali", ["#f4f8fe", "#84b9f3", "#1757ac"])

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "axes.edgecolor": "#bdbdbd",
    "axes.labelcolor": METIN,
    "axes.titlesize": 13,
    "axes.titleweight": "bold",
    "axes.titlecolor": METIN,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.color": IZGARA,
    "grid.linewidth": 0.8,
    "axes.axisbelow": True,
    "xtick.color": METIN2,
    "ytick.color": METIN2,
    "legend.frameon": False,
    "figure.dpi": 100,
    "savefig.dpi": 200,
    "savefig.bbox": "tight",
})


def kaydet(fig, ad):
    fig.savefig(os.path.join(GRAFIK, ad), facecolor="white")
    plt.close(fig)
    print(f"   grafik kaydedildi: grafikler/{ad}")


def baslik(metin):
    print("\n" + "=" * 70 + f"\n{metin}\n" + "=" * 70)


# =========================================================== 1. VERİYİ TANIMA
baslik("1. VERİYİ YÜKLEME VE TANIMA")
ham = load_breast_cancer()
X = pd.DataFrame(ham.data, columns=ham.feature_names)
# scikit-learn'de 0 = malign, 1 = benign. Tıbbi açıdan "pozitif" sınıf
# kötü huylu tümör olduğu için etiketleri ters çeviriyoruz: 1 = Malign.
y = pd.Series(1 - ham.target, name="tani")
sinif_adi = y.map({0: "Benign", 1: "Malign"})

print(f"Gözlem sayısı : {X.shape[0]}")
print(f"Özellik sayısı: {X.shape[1]}")
print(f"Eksik değer   : {int(X.isna().sum().sum())}")
print(f"Tekrarlı satır: {int(X.duplicated().sum())}")
dagilim = sinif_adi.value_counts()
print("Sınıf dağılımı:\n" + dagilim.to_string())

X.describe().T.round(3).to_csv(os.path.join(SONUC, "tanimlayici_istatistikler.csv"))

# --- Grafik 1: Sınıf dağılımı
fig, ax = plt.subplots(figsize=(6, 4))
siralama = ["Benign", "Malign"]
degerler = [dagilim[s] for s in siralama]
cubuklar = ax.bar(siralama, degerler, color=[SINIF_RENK[s] for s in siralama], width=0.55)
for c, d in zip(cubuklar, degerler):
    ax.text(c.get_x() + c.get_width() / 2, d + 6, f"{d}  (%{d / len(y) * 100:.1f})",
            ha="center", color=METIN, fontsize=11)
ax.set_title("Sınıf dağılımı")
ax.set_ylabel("Hasta sayısı")
ax.set_ylim(0, max(degerler) * 1.15)
ax.grid(axis="x", visible=False)
kaydet(fig, "01_sinif_dagilimi.png")

# --- Hedefle korelasyon: hangi özellikler tanıyla en çok ilişkili?
hedef_kor = X.corrwith(y).sort_values(ascending=False)
hedef_kor.round(4).to_csv(os.path.join(SONUC, "hedef_korelasyonu.csv"), header=["korelasyon"])
print("\nTanı ile en yüksek korelasyonlu 5 özellik:")
print(hedef_kor.head(5).round(3).to_string())

# --- Grafik 2: Korelasyon ısı haritası ("mean" özellikleri)
ort_ozellik = [c for c in X.columns if c.startswith("mean")]
kor = X[ort_ozellik].corr()
fig, ax = plt.subplots(figsize=(8.5, 7))
im = ax.imshow(kor, cmap=IRAKSAK, vmin=-1, vmax=1)
kisa = [c.replace("mean ", "") for c in ort_ozellik]
ax.set_xticks(range(len(kisa)), kisa, rotation=45, ha="right")
ax.set_yticks(range(len(kisa)), kisa)
ax.grid(False)
for i in range(len(kisa)):
    for j in range(len(kisa)):
        v = kor.iloc[i, j]
        ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=8,
                color="white" if abs(v) > 0.6 else METIN)
fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04, label="Pearson korelasyonu")
ax.set_title("Ortalama özellikler arası korelasyon")
kaydet(fig, "02_korelasyon_isi_haritasi.png")

# --- Grafik 3: En ayırt edici 4 özelliğin sınıflara göre dağılımı
en_iyi4 = hedef_kor.abs().sort_values(ascending=False).index[:4]
fig, eksenler = plt.subplots(1, 4, figsize=(14, 3.8))
for ax, oz in zip(eksenler, en_iyi4):
    for s in siralama:
        ax.hist(X.loc[sinif_adi == s, oz], bins=25, alpha=0.65,
                color=SINIF_RENK[s], label=s, edgecolor="white", linewidth=0.5)
    ax.set_title(oz, fontsize=11)
    ax.set_yticks([])
    ax.grid(axis="y", visible=False)
eksenler[0].set_ylabel("Frekans")
eksenler[0].legend(loc="upper right")
fig.suptitle("Tanıyı en iyi ayıran 4 özelliğin dağılımı", fontweight="bold", y=1.03)
kaydet(fig, "03_ayirt_edici_ozellikler.png")

# ======================================================= 2. VERİ HAZIRLAMA
baslik("2. VERİ HAZIRLAMA")
# Sınıf oranı korunarak %80 eğitim / %20 test ayrımı (stratify)
X_egitim, X_test, y_egitim, y_test = train_test_split(
    X, y, test_size=0.20, stratify=y, random_state=RASTGELE)
print(f"Eğitim: {X_egitim.shape[0]} örnek | Test: {X_test.shape[0]} örnek")
print("Ölçekleme (StandardScaler) Pipeline içinde yapılır -> veri sızıntısı önlenir.")

# ======================================================= 3. PCA
baslik("3. BOYUT İNDİRGEME (PCA)")
olcekli = StandardScaler().fit_transform(X)
pca_tam = PCA().fit(olcekli)
kumulatif = np.cumsum(pca_tam.explained_variance_ratio_)
bilesen_95 = int(np.argmax(kumulatif >= 0.95) + 1)
print(f"İlk 2 bileşen varyansın %{kumulatif[1] * 100:.1f}'ini açıklıyor.")
print(f"Varyansın %95'i için {bilesen_95} bileşen yeterli (30 yerine).")

pca2 = PCA(n_components=2).fit_transform(olcekli)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 4.8))
for s in siralama:
    m = (sinif_adi == s).values
    ax1.scatter(pca2[m, 0], pca2[m, 1], s=28, alpha=0.75, color=SINIF_RENK[s],
                edgecolor="white", linewidth=0.6, label=s)
ax1.set_xlabel(f"PC1 (%{pca_tam.explained_variance_ratio_[0] * 100:.1f})")
ax1.set_ylabel(f"PC2 (%{pca_tam.explained_variance_ratio_[1] * 100:.1f})")
ax1.set_title("Hastaların 2 boyutlu PCA görünümü")
ax1.legend()
x_eks = np.arange(1, len(kumulatif) + 1)
ax2.plot(x_eks, kumulatif * 100, color=RENK[0], linewidth=2, marker="o", markersize=4)
ax2.axhline(95, color=METIN2, linestyle="--", linewidth=1)
ax2.axvline(bilesen_95, color=METIN2, linestyle="--", linewidth=1)
ax2.annotate(f"{bilesen_95} bileşen → %95", (bilesen_95, 95), xytext=(bilesen_95 + 2, 80),
             color=METIN, arrowprops=dict(arrowstyle="->", color=METIN2))
ax2.set_xlabel("Bileşen sayısı")
ax2.set_ylabel("Kümülatif açıklanan varyans (%)")
ax2.set_title("Açıklanan varyans")
kaydet(fig, "04_pca.png")

# ======================================================= 4. MODELLEME
baslik("4. MODELLEME - 7 ALGORİTMA, 5 KATLI ÇAPRAZ DOĞRULAMA")


def boru(model):
    """Her model ölçekleme + sınıflandırıcıdan oluşan bir Pipeline'dır."""
    return Pipeline([("olcek", StandardScaler()), ("model", model)])


modeller = {
    "Lojistik Regresyon": boru(LogisticRegression(max_iter=5000, random_state=RASTGELE)),
    "K-En Yakın Komşu": boru(KNeighborsClassifier()),
    "Karar Ağacı": boru(DecisionTreeClassifier(random_state=RASTGELE)),
    "Rastgele Orman": boru(RandomForestClassifier(random_state=RASTGELE)),
    "Destek Vektör Mak.": boru(SVC(probability=True, random_state=RASTGELE)),
    "Naive Bayes": boru(GaussianNB()),
    "Gradient Boosting": boru(GradientBoostingClassifier(random_state=RASTGELE)),
}

kfold = StratifiedKFold(n_splits=5, shuffle=True, random_state=RASTGELE)
satirlar, olasiliklar = [], {}
for ad, model in modeller.items():
    cv = cross_val_score(model, X_egitim, y_egitim, cv=kfold, scoring="accuracy")
    model.fit(X_egitim, y_egitim)
    tahmin = model.predict(X_test)
    olas = model.predict_proba(X_test)[:, 1]
    olasiliklar[ad] = olas
    satirlar.append({
        "Model": ad,
        "CV Doğruluk": cv.mean(),
        "CV Std": cv.std(),
        "Test Doğruluk": accuracy_score(y_test, tahmin),
        "Kesinlik": precision_score(y_test, tahmin),
        "Duyarlılık": recall_score(y_test, tahmin),
        "F1": f1_score(y_test, tahmin),
        "ROC-AUC": roc_auc_score(y_test, olas),
    })
    print(f"{ad:<20} CV={cv.mean():.4f}±{cv.std():.4f}  Test={satirlar[-1]['Test Doğruluk']:.4f}"
          f"  Duyarlılık={satirlar[-1]['Duyarlılık']:.4f}  AUC={satirlar[-1]['ROC-AUC']:.4f}")

sonuc_df = pd.DataFrame(satirlar).sort_values(["F1", "ROC-AUC"], ascending=False).reset_index(drop=True)
sonuc_df.round(4).to_csv(os.path.join(SONUC, "model_karsilastirma.csv"), index=False)

# --- Grafik 5: Model karşılaştırma (F1 skoru, yatay çubuk)
fig, ax = plt.subplots(figsize=(8.5, 4.5))
siralı = sonuc_df.sort_values("F1")
# Farklar küçük olduğu için sıfırdan başlamayan eksende nokta grafiği kullanılır
ax.scatter(siralı["F1"] * 100, siralı["Model"], s=90, color=RENK[0], zorder=3,
           edgecolor="white", linewidth=2)
for i, f1 in enumerate(siralı["F1"]):
    ax.text(f1 * 100 + 0.35, i, f"%{f1 * 100:.1f}", va="center", color=METIN, fontsize=10)
ax.set_xlim(86, 100)
ax.set_xlabel("Test seti F1 skoru (%)")
ax.set_title("Modellerin test performansı (F1)")
ax.grid(axis="y", color=IZGARA)
ax.grid(axis="x", visible=False)
kaydet(fig, "05_model_karsilastirma.png")

# --- Grafik 6: ROC eğrileri
fig, ax = plt.subplots(figsize=(7, 6))
for i, ad in enumerate(modeller):
    fpr, tpr, _ = roc_curve(y_test, olasiliklar[ad])
    ax.plot(fpr, tpr, color=RENK[i], linewidth=2,
            label=f"{ad} (AUC={roc_auc_score(y_test, olasiliklar[ad]):.3f})")
ax.plot([0, 1], [0, 1], color="#bdbdbd", linestyle="--", linewidth=1)
ax.set_xlabel("Yanlış pozitif oranı")
ax.set_ylabel("Doğru pozitif oranı (duyarlılık)")
ax.set_title("ROC eğrileri - test seti")
ax.legend(loc="lower right", fontsize=9)
kaydet(fig, "06_roc_egrileri.png")

# ======================================================= 5. HİPERPARAMETRE
baslik("5. HİPERPARAMETRE OPTİMİZASYONU (GridSearchCV)")
izgaralar = {
    "Destek Vektör Mak.": (boru(SVC(probability=True, random_state=RASTGELE)), {
        "model__C": [0.1, 1, 10, 100],
        "model__gamma": ["scale", 0.01, 0.001],
        "model__kernel": ["rbf", "linear"],
    }),
    "Lojistik Regresyon": (boru(LogisticRegression(max_iter=5000, random_state=RASTGELE)), {
        "model__C": [0.01, 0.1, 1, 10, 100],
    }),
    "Rastgele Orman": (boru(RandomForestClassifier(random_state=RASTGELE)), {
        "model__n_estimators": [100, 300],
        "model__max_depth": [None, 5, 10],
        "model__min_samples_leaf": [1, 2],
    }),
}
ayarli = []
en_iyi_model, en_iyi_ad, en_iyi_skor = None, None, -1
for ad, (model, izgara) in izgaralar.items():
    gs = GridSearchCV(model, izgara, cv=kfold, scoring="f1", n_jobs=-1)
    gs.fit(X_egitim, y_egitim)
    tahmin = gs.predict(X_test)
    olas = gs.predict_proba(X_test)[:, 1]
    satir = {
        "Model": ad,
        "En iyi parametreler": {k.replace("model__", ""): v for k, v in gs.best_params_.items()},
        "CV F1": gs.best_score_,
        "Test Doğruluk": accuracy_score(y_test, tahmin),
        "Duyarlılık": recall_score(y_test, tahmin),
        "F1": f1_score(y_test, tahmin),
        "ROC-AUC": roc_auc_score(y_test, olas),
    }
    ayarli.append(satir)
    print(f"{ad:<20} {satir['En iyi parametreler']}  CV-F1={gs.best_score_:.4f}  Test-F1={satir['F1']:.4f}")
    # Seçimi eğitim verisindeki çapraz doğrulama skoruna göre yapıyoruz (test setine bakmadan)
    if gs.best_score_ > en_iyi_skor:
        en_iyi_model, en_iyi_ad, en_iyi_skor = gs.best_estimator_, ad, gs.best_score_

pd.DataFrame(ayarli).assign(**{"En iyi parametreler": lambda d: d["En iyi parametreler"].astype(str)}) \
    .round(4).to_csv(os.path.join(SONUC, "hiperparametre_sonuclari.csv"), index=False)
print(f"\nSeçilen nihai model (en yüksek CV-F1): {en_iyi_ad}")

# --- Grafik 7: Nihai modelin karışıklık matrisi
son_tahmin = en_iyi_model.predict(X_test)
km = confusion_matrix(y_test, son_tahmin)
fig, ax = plt.subplots(figsize=(5.5, 4.8))
ax.imshow(km, cmap=SIRALI)
etiket = ["Benign", "Malign"]
ax.set_xticks([0, 1], etiket)
ax.set_yticks([0, 1], etiket)
ax.set_xlabel("Tahmin edilen")
ax.set_ylabel("Gerçek")
ax.grid(False)
aciklama = [["Doğru negatif", "Yanlış pozitif"], ["Yanlış negatif", "Doğru pozitif"]]
for i in range(2):
    for j in range(2):
        ax.text(j, i, f"{km[i, j]}\n{aciklama[i][j]}", ha="center", va="center", fontsize=12,
                color="white" if km[i, j] > km.max() / 2 else METIN)
ax.set_title(f"Karışıklık matrisi - {en_iyi_ad} (ayarlı)")
kaydet(fig, "07_karisiklik_matrisi.png")


# ======================================================= 5b. KARAR EŞİĞİ
baslik("5b. KARAR EŞİĞİ ANALİZİ (kaçırılan tümörleri azaltmak)")
# Modeller varsayılan olarak olasılık >= 0.50 ise "malign" der. Tıpta bir kanseri
# kaçırmak (yanlış negatif), sağlıklı birini ileri tetkike göndermekten çok daha
# maliyetlidir. Eşiği EĞİTİM verisindeki çapraz doğrulama olasılıklarıyla seçiyoruz;
# test setine bakarak seçmek hile (veri sızıntısı) olurdu.
cv_olas = cross_val_predict(en_iyi_model, X_egitim, y_egitim, cv=kfold, method="predict_proba")[:, 1]
kes, duy, esikler = precision_recall_curve(y_egitim, cv_olas)
HEDEF_DUY = 0.98
uygun = np.where(duy[:-1] >= HEDEF_DUY)[0]
secilen_esik = float(esikler[uygun[-1]])  # hedef duyarlılığı sağlayan en yüksek eşik
test_olas = en_iyi_model.predict_proba(X_test)[:, 1]
esik_tahmin = (test_olas >= secilen_esik).astype(int)
km_esik = confusion_matrix(y_test, esik_tahmin)
esik_sonuc = {
    "esik": secilen_esik,
    "dogruluk": float(accuracy_score(y_test, esik_tahmin)),
    "duyarlilik": float(recall_score(y_test, esik_tahmin)),
    "kesinlik": float(precision_score(y_test, esik_tahmin)),
    "f1": float(f1_score(y_test, esik_tahmin)),
    "FN": int(km_esik[1, 0]),
    "FP": int(km_esik[0, 1]),
}
print(f"Seçilen eşik: {secilen_esik:.3f} (eğitim CV'de duyarlılık >= %{HEDEF_DUY * 100:.0f})")
print(f"Test -> duyarlılık %{esik_sonuc['duyarlilik'] * 100:.1f}, kesinlik %{esik_sonuc['kesinlik'] * 100:.1f}, "
      f"kaçırılan malign: {esik_sonuc['FN']}, gereksiz alarm: {esik_sonuc['FP']}")

fig, ax = plt.subplots(figsize=(8, 4.5))
ax.plot(esikler, kes[:-1] * 100, color=RENK[0], linewidth=2)
ax.plot(esikler, duy[:-1] * 100, color=RENK[1], linewidth=2)
ax.text(0.30, 90.8, "Kesinlik", color=METIN, ha="center", va="top")
ax.text(0.30, 97.8, "Duyarlılık", color=METIN, ha="center", va="bottom")
ax.axvline(0.5, color="#bdbdbd", linestyle="--", linewidth=1)
ax.axvline(secilen_esik, color=METIN2, linestyle="--", linewidth=1)
ax.text(0.5, 71, " varsayılan\n 0.50", color=METIN2, fontsize=9)
ax.text(secilen_esik, 71, f" seçilen\n {secilen_esik:.2f}", color=METIN2, fontsize=9)
ax.set_xlim(0, 1)
ax.set_ylim(70, 101)
ax.set_xlabel("Karar eşiği (malign olasılığı)")
ax.set_ylabel("Değer (%)")
ax.set_title("Eşik değiştikçe kesinlik ve duyarlılık (eğitim, 5 katlı CV)")
kaydet(fig, "09_esik_analizi.png")

# --- Grafik 8: Özellik önemleri (Rastgele Orman)
rf = RandomForestClassifier(n_estimators=300, random_state=RASTGELE).fit(X_egitim, y_egitim)
onem = pd.Series(rf.feature_importances_, index=X.columns).sort_values(ascending=False)
onem.round(4).to_csv(os.path.join(SONUC, "ozellik_onemleri.csv"), header=["onem"])
fig, ax = plt.subplots(figsize=(8.5, 5))
ilk10 = onem.head(10)[::-1]
ax.barh(ilk10.index, ilk10.values * 100, color=RENK[0], height=0.6)
for i, v in enumerate(ilk10.values):
    ax.text(v * 100 + 0.2, i, f"%{v * 100:.1f}", va="center", color=METIN, fontsize=10)
ax.set_xlabel("Önem (%)")
ax.set_title("En önemli 10 özellik - Rastgele Orman")
ax.grid(axis="y", visible=False)
kaydet(fig, "08_ozellik_onemleri.png")

# ======================================================= 6. ÖZET
baslik("6. ÖZET")
tn, fp, fn, tp = km.ravel()
ozet = {
    "gozlem": int(X.shape[0]),
    "ozellik": int(X.shape[1]),
    "eksik_deger": int(X.isna().sum().sum()),
    "benign": int(dagilim["Benign"]),
    "malign": int(dagilim["Malign"]),
    "egitim": int(len(X_egitim)),
    "test": int(len(X_test)),
    "pca_2_varyans": float(kumulatif[1]),
    "pca_95_bilesen": bilesen_95,
    "hedef_kor_ilk5": {k: float(v) for k, v in hedef_kor.head(5).items()},
    "onem_ilk5": {k: float(v) for k, v in onem.head(5).items()},
    "modeller": sonuc_df.to_dict(orient="records"),
    "ayarli_modeller": ayarli,
    "nihai_model": en_iyi_ad,
    "karisiklik": {"TN": int(tn), "FP": int(fp), "FN": int(fn), "TP": int(tp)},
    "nihai_dogruluk": float(accuracy_score(y_test, son_tahmin)),
    "nihai_duyarlilik": float(recall_score(y_test, son_tahmin)),
    "nihai_kesinlik": float(precision_score(y_test, son_tahmin)),
    "nihai_f1": float(f1_score(y_test, son_tahmin)),
    "esik_analizi": esik_sonuc,
    "nihai_auc": float(roc_auc_score(y_test, en_iyi_model.predict_proba(X_test)[:, 1])),
}
with open(os.path.join(SONUC, "ozet.json"), "w", encoding="utf-8") as f:
    json.dump(ozet, f, ensure_ascii=False, indent=2, default=str)

print(f"Nihai model : {en_iyi_ad}")
print(f"Doğruluk    : %{ozet['nihai_dogruluk'] * 100:.2f}")
print(f"Duyarlılık  : %{ozet['nihai_duyarlilik'] * 100:.2f}  (kaçırılan malign tümör: {fn})")
print(f"F1 / AUC    : {ozet['nihai_f1']:.4f} / {ozet['nihai_auc']:.4f}")
print("\nTüm çıktılar 'grafikler/' ve 'sonuclar/' klasörlerine kaydedildi.")
