
# YATT (Yapay Zekâ Destekli Talep Tahmin Sistemi)

YATT, perakende sektöründe envanter yönetimini optimize etmek ve tedarik zinciri maliyetlerini düşürmek amacıyla geliştirilmiş **Çok Değişkenli Zaman Serisi Tahmin** sistemidir.

Bu proje, **Mühendislikte İnovasyon ve Girişimcilik** dersi kapsamında kurumsal bir yazılım ürünü (SaaS) vizyonuyla geliştirilmiştir.

---

## 📌 Projenin Amacı ve Yapılan İşler

* **Veri Filtreleme:** Walmart M5 ham veri seti, donanım kaynaklarını optimize etmek amacıyla **California (CA) eyaleti** ve **FOODS (Gıda)** kategorisi bazında filtrelenmiştir. Eyalet düzeyinde birleştirilen veri, net **1.437 benzersiz gıda ürününe** indirgenmiştir.
* **Veri Ön İşleme:** Günlük satış matrisi dikey zaman serisine (`Melt`) çevrilmiş ve `year-month` bazında aylık toplamlara indirgenerek **89.094 satırlık** nihai temiz veri seti elde edilmiştir. Eksik veriler **Doğrusal İnterpolasyon** ile doldurulmuştur.
* **Öznitelik Mühendisliği:** Modellerin doğruluğunu artırmak için `quarter` (çeyrek dönem), `has_event` (özel gün bayrağı), `sales_lag_1` ve `sales_lag_2` (1 ve 2 ay önceki satış geçmişi) öznitelikleri türetilmiştir.

---

## 📊 Veri Yapısı (Sütun Tanımları)

* `item_id`: Ürünün benzersiz alfa-nümerik kodu (Örn: FOODS_1_001).
* `year` / `month` / `quarter`: Zaman ve dönem girdileri.
* `has_event`: Ay içindeki özel gün ve etkinlik varlık durumu ($0/1$).
* `sales_lag_1` / `sales_lag_2`: Ürünün 1 ve 2 ay önceki net satış adedi ($X$ girdileri).
* **`total_sales`**: Tahmin edilecek olan, ilgili ayın toplam satış miktarı ($Y$ hedefi).

---

## 💻 Kurulum ve Çalıştırma Talimatı

Projenin yerel bilgisayarınızda veya Google Colab üzerinde çalıştırılması için gerekli adımlar aşağıdadır:

### 1. Gereksinimler

Projenin çalışması için bilgisayarınızda **Python 3.8+** sürümünün ve aşağıdaki kütüphanelerin yüklü olması gerekir:

* `pandas`
* `numpy`
* `scikit-learn`

### 2. Kurulum Adımları

**Adım 1: Repoyu bilgisayarınıza indirin:**

```bash
git clone https://github.com/Ahmetfatihmentes/MUH402--YATT-Yapay-Zeka-Ile-Talep-Tahmin.git
cd MUH402--YATT-Yapay-Zeka-Ile-Talep-Tahmin

```

**Adım 2: Gerekli kütüphaneleri yükleyin:**

```bash
pip install pandas numpy scikit-learn

```

**Adım 3: Veri setlerini ekleyin:**
Kaggle'dan indirilen `sales_train_validation.csv` ve `calendar.csv` dosyalarını projenin ana dizinine (kod dosyalarıyla yan yana) kopyalayın.

**Adım 4: Kodu çalıştırın:**

```bash
python dataset.py

```

*İşlem tamamlandığında, makine öğrenmesi ekibinin doğrudan kullanacağı `walmart_monthly_cleaned.csv` dosyası otomatik olarak kök dizinde oluşacaktır.*

---

**Geliştirici Grubu:** Veri Mühendisi 1

**Proje Dönemi:** Mart 2011 – Nisan 2016 Analitiği

