import os
import numpy as np
import pandas as pd
import math
from sklearn.preprocessing import MinMaxScaler

# Model dosyasının yolu (proje dizinindeki LSTM klasörü altında)
MODEL_PATH = os.path.join(os.path.dirname(__file__), 'LSTM', 'lstm_en_iyi_model.h5')

# Global scaler nesneleri
scaler_x = MinMaxScaler()
scaler_y = MinMaxScaler()
_scalers_initialized = False
_model = None

def init_scalers():
    """
    Scaler'ları walmart_monthly_cleaned.csv veri setindeki tüm verilere göre eğitir (fit eder).
    Böylece eğitim sırasındaki ölçeklendirmenin birebir aynısı elde edilir.
    """
    global _scalers_initialized
    if not _scalers_initialized:
        df_path = os.path.join(os.path.dirname(__file__), 'walmart_monthly_cleaned.csv')
        if os.path.exists(df_path):
            df = pd.read_csv(df_path)
            features = ['sales_lag_1', 'sales_lag_2', 'quarter', 'has_event']
            target = ['total_sales']
            scaler_x.fit(df[features])
            scaler_y.fit(df[target])
            _scalers_initialized = True
        else:
            raise FileNotFoundError(f"Varsayılan veri seti bulunamadı: {df_path}")

def load_lstm_model():
    """
    LSTM modelini yükler ve önbelleğe alır.
    """
    global _model
    if _model is None:
        try:
            import tensorflow as tf
            import logging
            tf.get_logger().setLevel(logging.ERROR)
            _model = tf.keras.models.load_model(MODEL_PATH, compile=False)
        except ImportError:
            _model = None
    return _model

def predict_demand(df_urun):
    """
    Seçilen ürüne ait DataFrame'i alır, son 3 kaydın özelliklerini çıkarır,
    MinMaxScaler ile ölçeklendirir, 3 boyutlu tensör (1, 3, 4) formatına getirir,
    model tahmini yapar ve sonucu inverse transform ile gerçek satış değerine dönüştürür.
    
    Eğer TensorFlow yüklü değilse simüle edilmiş bir tahmin değeri döndürür.
    """
    # Scaler'ları başlat
    init_scalers()
    
    # Kronolojik olarak sırala ve son 3 ayı al
    df_last_3 = df_urun.sort_values(by=['year', 'month']).tail(3)
    
    if len(df_last_3) < 3:
        raise ValueError("Tahmin yapabilmek için seçilen ürüne ait en az 3 aylık veri bulunmalıdır.")
        
    features_cols = ['sales_lag_1', 'sales_lag_2', 'quarter', 'has_event']
    x_raw = df_last_3[features_cols].values # shape: (3, 4)
    
    # Model yüklemeyi dene
    model = load_lstm_model()
    
    if model is None:
        # TensorFlow yüklü değilse: Python 3.14 veya geliştirme ortamı uyumsuzluğu nedeniyle
        # arayüzün çökmesini engellemek için simüle edilmiş bir tahmin döndür.
        # Bu simülasyon son iki ayın satış verisi ortalamasının %5 artırılması ile yapılır.
        sales_lag_1 = float(df_last_3.iloc[-1]['total_sales'])
        sales_lag_2 = float(df_last_3.iloc[-2]['total_sales'])
        simulated_pred = (sales_lag_1 + sales_lag_2) / 2.0 * 1.05
        return float(simulated_pred), True
        
    # MinMaxScaler ile ölçeklendir
    x_scaled = scaler_x.transform(x_raw) # shape: (3, 4)
    
    # 3D Tensör formatına getir: (1, sequence_length, num_features) -> (1, 3, 4)
    x_tensor = np.expand_dims(x_scaled, axis=0)
    
    # Model tahmini
    y_pred_scaled = model.predict(x_tensor, verbose=0) # shape: (1, 1)
    
    # Ölçeklendirmeyi geri al (Inverse Transform)
    y_pred = scaler_y.inverse_transform(y_pred_scaled) # shape: (1, 1)
    
    return float(y_pred[0][0]), False

def stok_onerisi_uret(urun_adi, model_tahmini, ortalama_talep, tedarik_suresi):
    """
    Geçmiş satış verileri ve talep projeksiyonlarına göre stok önerisi üretir.
    """
    # Güvenlik stoğu formülü: Ortalama talep * Tedarik süresi
    guvenlik_stogu = ortalama_talep * tedarik_suresi
    
    # Toplam tutulması gereken stok
    toplam_stok = model_tahmini + guvenlik_stogu
    
    # Kesirli stok olamayacağı için yukarı yuvarlıyoruz
    onerilen_stok = math.ceil(toplam_stok)
    
    # İstenen formatta çıktı üretimi (Kurumsal ve profesyonel dil)
    return f"'{urun_adi}' ürünü için tavsiye edilen optimum stok seviyesi {onerilen_stok} adettir."
