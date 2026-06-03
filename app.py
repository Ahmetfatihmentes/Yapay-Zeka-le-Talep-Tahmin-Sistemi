import streamlit as st
import pandas as pd
import base64
from utils import predict_demand, stok_onerisi_uret

def get_base64_image(image_path):
    import os
    if os.path.exists(image_path):
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode()
    return ""

logo_base64 = get_base64_image("rumeli_logo.png")

# 1. Sayfa Temel Ayarları (Streamlit gereksinimi: En başta olmalı)
st.set_page_config(
    page_title="Rumeli Satış Analiz ve Envanter Yönetim Paneli", 
    layout="wide"
)

# 2. Tema Yönetimi (Koyu Mod Sabit)
st.session_state.theme = 'dark'
if 'uploader_key' not in st.session_state:
    st.session_state.uploader_key = 0
if 'custom_df' not in st.session_state:
    st.session_state.custom_df = None

# Google Font "Inter" entegrasyonu ve genel CSS sıfırlama
st.markdown("""
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
    html, body, [data-testid="stAppViewContainer"], .stApp {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif !important;
    }
    </style>
""", unsafe_allow_html=True)

# Kurumsal Premium Koyu Tema Görünümü & Tam Okunabilirlik
st.markdown("""
    <style>
    /* Arka Plan ve Metin Renkleri (SaaS Violet Dark Glow) */
    .stApp {
        background-color: #06030E !important;
        background-image: radial-gradient(circle at 50% -20%, rgba(139, 92, 246, 0.15) 0%, rgba(6, 3, 14, 0) 65%), 
                          radial-gradient(circle at 10% 85%, rgba(139, 92, 246, 0.05) 0%, rgba(6, 3, 14, 0) 50%) !important;
        background-attachment: fixed !important;
        color: #F3F4F6 !important;
    }
    .stApp p, .stApp span, .stApp label, .stApp li, .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp h6 {
        color: #F3F4F6 !important;
    }
    /* Kenar Çubuğu (Sidebar) */
    section[data-testid="stSidebar"] {
        background-color: #0B0818 !important;
        border-right: 1px solid rgba(139, 92, 246, 0.08) !important;
    }
    section[data-testid="stSidebar"] p, section[data-testid="stSidebar"] span, section[data-testid="stSidebar"] label, section[data-testid="stSidebar"] h1, section[data-testid="stSidebar"] h2, section[data-testid="stSidebar"] h3 {
        color: #9CA3AF !important;
    }
    /* Metrik Kartları */
    div[data-testid="stMetricValue"] {
        color: #A78BFA !important;
        font-size: 2.0rem !important;
        font-weight: 600 !important;
        text-shadow: 0 0 12px rgba(167, 139, 250, 0.25);
    }
    div[data-testid="stMetricLabel"] {
        color: #9CA3AF !important;
    }
    div[data-testid="stMetric"] {
        background: rgba(20, 15, 38, 0.6) !important;
        border: 1px solid rgba(139, 92, 246, 0.1) !important;
        padding: 16px 20px !important;
        border-radius: 12px !important;
        box-shadow: 0 4px 24px rgba(0, 0, 0, 0.25) !important;
    }
    /* Sekmeler (Tabs) */
    button[data-baseweb="tab"] {
        color: #9CA3AF !important;
    }
    button[aria-selected="true"] {
        color: #A78BFA !important;
        border-bottom-color: #8B5CF6 !important;
    }
    /* Standart Butonlar */
    div.stButton > button {
        background: linear-gradient(135deg, #6D28D9, #8B5CF6) !important;
        color: white !important;
        border: 1px solid rgba(139, 92, 246, 0.2) !important;
        padding: 10px 24px !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        box-shadow: 0 4px 14px rgba(109, 40, 217, 0.3) !important;
        transition: all 0.3s ease !important;
    }
    div.stButton > button:hover {
        background: linear-gradient(135deg, #7C3AED, #A78BFA) !important;
        box-shadow: 0 6px 20px rgba(124, 58, 237, 0.5) !important;
        transform: translateY(-1px) !important;
    }
    /* Envanter Öneri Kartı (Stok Planlama Önerisi) */
    .stok-karti {
        background-color: rgba(139, 92, 246, 0.04) !important;
        border: 1px solid rgba(139, 92, 246, 0.15) !important;
        border-left: 4px solid #8B5CF6 !important;
        color: #F3F4F6 !important;
        box-shadow: 0 4px 20px rgba(139, 92, 246, 0.05) !important;
    }
    /* Form elemanları */
    div[data-baseweb="select"] > div {
        background-color: #0E0A20 !important;
        color: #F3F4F6 !important;
        border: 1px solid rgba(139, 92, 246, 0.12) !important;
        border-radius: 8px !important;
    }
    div[role="listbox"] {
        background-color: #0E0A20 !important;
        color: #F3F4F6 !important;
        border: 1px solid rgba(139, 92, 246, 0.12) !important;
    }
    /* Dosya Yükleyici (File Uploader) */
    div[data-testid="stFileUploader"] {
        background-color: rgba(15, 10, 28, 0.6) !important;
        border: 1px dashed rgba(139, 92, 246, 0.2) !important;
        border-radius: 12px !important;
        padding: 20px !important;
        box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.2) !important;
    }
    div[data-testid="stFileUploader"]:hover {
        border-color: rgba(139, 92, 246, 0.4) !important;
    }
    div[data-testid="stFileUploader"] section {
        background-color: transparent !important;
    }
    div[data-testid="stFileUploader"] section button {
        background: linear-gradient(135deg, #6D28D9, #8B5CF6) !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 8px 18px !important;
        box-shadow: 0 4px 10px rgba(109, 40, 217, 0.2) !important;
    }
    div[data-testid="stFileUploader"] section button:hover {
        background: linear-gradient(135deg, #7C3AED, #A78BFA) !important;
        box-shadow: 0 6px 16px rgba(124, 58, 237, 0.4) !important;
    }
    /* Hide all original children inside the button to prevent text overlaps and translation duplication */
    div[data-testid="stFileUploader"] section button * {
        display: none !important;
    }
    div[data-testid="stFileUploader"] section button::after {
        content: "Dosya Seç" !important;
        color: white !important;
        font-size: 14px !important;
        font-weight: 500 !important;
        line-height: 1.2 !important;
        display: inline-block !important;
    }
    div[data-testid="stFileUploader"] p, div[data-testid="stFileUploader"] span, div[data-testid="stFileUploader"] small {
        color: #9CA3AF !important;
    }
    </style>
""", unsafe_allow_html=True)

# 0. Veri Yükleme Performans Optimizasyonu (Önbellekleme)
@st.cache_data
def load_data(file_source):
    """
    Pandas ile CSV dosyasını okur ve st.cache_data kullanarak veriyi önbelleğe alır.
    """
    return pd.read_csv(file_source)

def get_active_df():
    """
    Aktif veri setini döndürür. Kullanıcı dosya yüklemişse onu, aksi takdirde varsayılanı yükler.
    """
    if 'custom_df' in st.session_state and st.session_state.custom_df is not None:
        return st.session_state.custom_df
    return load_data("walmart_monthly_cleaned.csv")

# 3. Yan Menü (Navigasyon) Kurulumu (Kenar Çubuğu)
st.sidebar.markdown(f"""
    <div style="display: flex; align-items: center; padding: 10px 0; margin-bottom: 10px;">
        <img src="data:image/png;base64,{logo_base64}" style="height: 40px; width: auto; margin-right: 10px; vertical-align: middle; object-fit: contain;">
        <span style="font-size: 20px; font-weight: 700; color: #FFFFFF; font-family: 'Inter', sans-serif; letter-spacing: -0.5px;">
            Rumeli <span style="color: #A78BFA; font-weight: 300;">Portal</span>
        </span>
    </div>
""", unsafe_allow_html=True)
st.sidebar.markdown("---")
menu = ["Genel Bakış", "Veri Entegrasyonu", "Talep ve Stok Planlaması"]
secim = st.sidebar.radio("Modül Seçin:", menu)

# 4. Global Üst Bilgi
st.markdown(f"""
    <div style="display: flex; align-items: center; padding-bottom: 15px; margin-bottom: 25px; border-bottom: 1px solid rgba(139, 92, 246, 0.08);">
        <img src="data:image/png;base64,{logo_base64}" style="height: 50px; width: auto; margin-right: 12px; vertical-align: middle; object-fit: contain;">
        <span style="font-size: 24px; font-weight: 700; color: #FFFFFF; font-family: 'Inter', sans-serif; letter-spacing: -0.5px;">
            Rumeli <span style="color: #A78BFA; font-weight: 300;">Satış Analiz ve Envanter Yönetim Paneli</span>
        </span>
    </div>
""", unsafe_allow_html=True)

# 4. Sayfa İçeriklerinin Yönlendirilmesi
if secim == "Genel Bakış":
    st.title("Satış Analiz ve Planlama Portalı")
    st.markdown("""
    Rumeli operasyonel verimliliğini artırmak amacıyla geliştirilen bu karar destek sistemi;
    geçmiş satış hareketlerini analiz eder, gelecek dönem taleplerini modeller ve optimum stok seviyelerini belirler.
    """)
    
    # 3-Kolonlu Sistem Yetenekleri Kartları (mockup tasarıma uygun SVG ikonlarla)
    st.markdown("""
    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 20px; margin-top: 25px; margin-bottom: 30px;">
        <!-- Card 1 -->
        <div style="background: rgba(20, 15, 38, 0.6); border: 1px solid rgba(139, 92, 246, 0.1); border-radius: 12px; padding: 24px; box-shadow: 0 4px 24px rgba(0,0,0,0.25);">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#A78BFA" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="margin-bottom: 12px;">
                <ellipse cx="12" cy="5" rx="9" ry="3"></ellipse>
                <path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"></path>
                <path d="M3 12c0 1.66 4 3 9 3s9-1.34 9-3"></path>
            </svg>
            <h4 style="margin: 0 0 10px 0; color: #FFFFFF; font-size: 17px; font-weight: 600; font-family: 'Inter', sans-serif;">Veri Entegrasyonu</h4>
            <p style="margin: 0; color: #9CA3AF; font-size: 13.5px; line-height: 1.5; font-family: 'Inter', sans-serif;">CSV formatındaki satış kayıtlarını kolayca sisteme aktarın, veri setinin genel özelliklerini ve istatistiksel dağılımlarını anında analiz edin.</p>
        </div>
        <!-- Card 2 -->
        <div style="background: rgba(20, 15, 38, 0.6); border: 1px solid rgba(139, 92, 246, 0.1); border-radius: 12px; padding: 24px; box-shadow: 0 4px 24px rgba(0,0,0,0.25);">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#A78BFA" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="margin-bottom: 12px;">
                <line x1="18" y1="20" x2="18" y2="10"></line>
                <line x1="12" y1="20" x2="12" y2="4"></line>
                <line x1="6" y1="20" x2="6" y2="14"></line>
            </svg>
            <h4 style="margin: 0 0 10px 0; color: #FFFFFF; font-size: 17px; font-weight: 600; font-family: 'Inter', sans-serif;">Talep Projeksiyonu</h4>
            <p style="margin: 0; color: #9CA3AF; font-size: 13.5px; line-height: 1.5; font-family: 'Inter', sans-serif;">Gelişmiş öngörü algoritmalarıyla geçmiş satış trendlerini inceleyerek bir sonraki döneme ait talep ve satış hacimlerini önceden belirleyin.</p>
        </div>
        <!-- Card 3 -->
        <div style="background: rgba(20, 15, 38, 0.6); border: 1px solid rgba(139, 92, 246, 0.1); border-radius: 12px; padding: 24px; box-shadow: 0 4px 24px rgba(0,0,0,0.25);">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#A78BFA" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="margin-bottom: 12px;">
                <path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"></path>
                <polyline points="3.27 6.96 12 12.01 20.73 6.96"></polyline>
                <line x1="12" y1="22.08" x2="12" y2="12"></line>
            </svg>
            <h4 style="margin: 0 0 10px 0; color: #FFFFFF; font-size: 17px; font-weight: 600; font-family: 'Inter', sans-serif;">Envanter Planlama</h4>
            <p style="margin: 0; color: #9CA3AF; font-size: 13.5px; line-height: 1.5; font-family: 'Inter', sans-serif;">Ortalama satışlar, güvenlik stoğu formülleri ve tedarik süreleri ile ürün bazında optimum hedef envanter seviyelerini hesaplayın.</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Sistem Genel Göstergeleri (Anlık Canlı Veritabanı KPI Kartları)
    st.markdown("### Sistem Genel Göstergeleri")
    with st.spinner("Genel göstergeler yükleniyor..."):
        try:
            df = get_active_df()
            if 'item_id' in df.columns:
                unique_items_count = df['item_id'].nunique()
            else:
                unique_items_count = 0
            total_rows = df.shape[0]
            total_sales = df['total_sales'].sum() if 'total_sales' in df.columns else 0
            avg_sales = df['total_sales'].mean() if 'total_sales' in df.columns else 0
        except Exception:
            unique_items_count, total_rows, total_sales, avg_sales = 0, 0, 0, 0
            
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric(label="Toplam Ürün Kalemi", value=f"{unique_items_count:,}" if unique_items_count > 0 else "N/A")
    with col2:
        st.metric(label="Toplam Kayıt (Satır)", value=f"{total_rows:,}" if total_rows > 0 else "N/A")
    with col3:
        st.metric(label="Kümülatif Satış (Adet)", value=f"{total_sales:,.0f}" if total_sales > 0 else "N/A")
    with col4:
        st.metric(label="Ortalama Aylık Satış", value=f"{avg_sales:,.2f}" if avg_sales > 0 else "N/A")

    st.markdown("---")
    st.info("Planlama süreçlerini başlatmak veya yeni bir satış tablosu yüklemek için sol menüdeki ilgili sekmeleri kullanabilirsiniz.")

elif secim == "Veri Entegrasyonu":
    st.title("Satış Verisi Entegrasyonu")
    st.markdown("Geçmiş satış verilerini sisteme yükleyebilir, veri setinin genel özelliklerini ve istatistiksel özetini inceleyebilirsiniz.")
    st.markdown("---")
    
    # 1. Dosya Yükleme Bölümü
    st.subheader("Veri Yükleme Paneli")
    uploaded_file = st.file_uploader(
        "Lütfen analiz etmek istediğiniz CSV dosyasını yükleyin:", 
        type=["csv"],
        key=f"uploaded_file_{st.session_state.uploader_key}",
        help="Sadece CSV uzantılı dosyalar desteklenmektedir."
    )
    
    # Dosya yüklenme durumuna göre veri saklama
    if uploaded_file is not None:
        try:
            st.session_state.custom_df = load_data(uploaded_file)
        except Exception as e:
            st.error(f"Veri yüklenirken hata oluştu: {e}")
            st.session_state.custom_df = None
            
    # Aktif Veri Durumu ve Kaldırma Butonu
    if st.session_state.custom_df is not None:
        st.success("Aktif Veri Kaynağı: Yüklenen Özel Veri Seti")
        if st.button("Yüklenen Dosyayı Kaldır ve Varsayılan Veriye Dön", type="secondary", use_container_width=True):
            st.session_state.custom_df = None
            st.session_state.uploader_key += 1
            st.rerun()
    else:
        st.info("Aktif Veri Kaynağı: Varsayılan Veri Seti (Rumeli Verileri) kullanılıyor.")
        
    # Veriyi Pandas DataFrame olarak oku
    with st.spinner("Veri seti yükleniyor, lütfen bekleyin..."):
        try:
            df = get_active_df()
        except Exception as e:
            st.error(f"Veri yüklenirken hata oluştu: {e}")
            st.stop()
            
    # 2. Metrik Kartları
    st.markdown("### Veri Seti Genel Göstergeleri")
    
    # Benzersiz ürün (item_id) sayısı tespiti
    if 'item_id' in df.columns:
        unique_items_count = df['item_id'].nunique()
    else:
        unique_items_count = "Bulunamadı"
        st.warning("Veri setinde 'item_id' sütunu bulunamadı.")
        
    total_rows = df.shape[0]
    total_sales = df['total_sales'].sum() if 'total_sales' in df.columns else 0
    avg_sales = df['total_sales'].mean() if 'total_sales' in df.columns else 0
    
    # Metrikleri yan yana kolonlarda göster
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="Toplam Ürün Kalemi",
            value=f"{unique_items_count:,}" if isinstance(unique_items_count, int) else unique_items_count
        )
    with col2:
        st.metric(
            label="Toplam Kayıt (Satır)",
            value=f"{total_rows:,}"
        )
    with col3:
        if 'total_sales' in df.columns:
            st.metric(
                label="Kümülatif Satış (Adet)",
                value=f"{total_sales:,.0f}"
            )
        else:
            st.metric(label="Toplam Satış", value="Bulunamadı")
    with col4:
        if 'total_sales' in df.columns:
            st.metric(
                label="Ortalama Aylık Satış (Adet)",
                value=f"{avg_sales:,.2f}"
            )
        else:
            st.metric(label="Ortalama Satış", value="Bulunamadı")
            
    st.markdown("---")
    
    # 3. Önizleme ve İstatistiksel Analiz Tabları
    tab_preview, tab_stats = st.tabs(["Veri Önizleme", "İstatistiksel Özet"])
    
    with tab_preview:
        st.subheader("Veri Seti Önizleme (İlk 5 Satır)")
        st.dataframe(df.head(5), use_container_width=True)
        
    with tab_stats:
        st.subheader("Değişkenlerin İstatistiksel Dağılım Özeti")
        st.dataframe(df.describe(), use_container_width=True)

elif secim == "Talep ve Stok Planlaması":
    st.title("Talep ve Stok Planlaması")
    st.markdown("Seçilen ürüne ait geçmiş satış trendlerini analiz ederek gelecek dönem talep projeksiyonlarını ve stok ihtiyaçlarını belirleyin.")
    st.markdown("---")
    
    # Aktif veriyi al
    df = get_active_df()
    
    # Ürün listesini dinamik olarak çek
    if 'item_id' in df.columns:
        urun_listesi = sorted([str(x) for x in df['item_id'].dropna().unique()])
    else:
        st.error("Veri setinde 'item_id' sütunu bulunamadı. Lütfen 'Veri Entegrasyonu' sekmesinden geçerli bir veri seti yükleyin.")
        st.stop()
        
    st.subheader("Planlama Parametreleri")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Eğer session_state'de secilen_urun varsa ve urun_listesi içinde bulunuyorsa, varsayılan olarak onu seçelim
        default_index = 0
        if 'secilen_urun' in st.session_state and st.session_state.secilen_urun in urun_listesi:
            default_index = urun_listesi.index(st.session_state.secilen_urun)
            
        secilen_urun = st.selectbox(
            "Ürün Kodu (item_id):", 
            urun_listesi, 
            index=default_index,
            help="Analiz etmek istediğiniz ürünü seçin."
        )
        st.session_state.secilen_urun = secilen_urun
        
        tedarik_suresi = st.slider(
            "Tedarik Süresi (Ay):", 
            min_value=0.5, 
            max_value=3.0, 
            value=1.0, 
            step=0.5,
            help="Sipariş edilen ürünün depoya ulaşması için geçen süre (ay bazında)."
        )
        
    # Seçilen ürüne göre veri analizini yap
    df_urun = df[df['item_id'].astype(str) == secilen_urun].sort_values(by=['year', 'month']).reset_index(drop=True)
    
    if len(df_urun) > 0:
        son_satir = df_urun.iloc[-1]
        son_yil = int(son_satir['year'])
        son_ay = int(son_satir['month'])
        
        # Bir sonraki yıl ve ay tahmini
        if son_ay == 12:
            tahmin_yil = son_yil + 1
            tahmin_ay = 1
        else:
            tahmin_yil = son_yil
            tahmin_ay = son_ay + 1
            
        # Çeyrek (quarter) hesabı
        tahmin_quarter = (tahmin_ay - 1) // 3 + 1
        
        # Sales Lags (Arka planda hesaplanan gecikme değerleri)
        if len(df_urun) >= 2:
            sales_lag_1 = float(df_urun.iloc[-1]['total_sales'])
            sales_lag_2 = float(df_urun.iloc[-2]['total_sales'])
        else:
            sales_lag_1 = float(df_urun.iloc[-1]['total_sales'])
            sales_lag_2 = 0.0
            
        # State'e kaydet (Backend'e gönderilmek üzere)
        st.session_state.sales_lag_1 = sales_lag_1
        st.session_state.sales_lag_2 = sales_lag_2
        st.session_state.tahmin_yil = tahmin_yil
        st.session_state.tahmin_ay = tahmin_ay
        st.session_state.tahmin_quarter = tahmin_quarter
    else:
        st.error("Seçilen ürüne ait veri bulunamadı.")
        st.stop()
        
    with col2:
        # Hedef planlama dönemini arayüzde göster
        st.markdown("**Hedef Planlama Dönemi**")
        
        # Güzel bir container içinde hedef dönemi gösterelim
        with st.container(border=True):
            sub_col1, sub_col2, sub_col3 = st.columns(3)
            with sub_col1:
                st.metric(label="Yıl", value=str(tahmin_yil))
            with sub_col2:
                st.metric(label="Ay", value=str(tahmin_ay))
            with sub_col3:
                st.metric(label="Çeyrek", value=f"Q{tahmin_quarter}")
                
    # Planlama Girdileri Özeti (Premium Görünüm)
    with st.container(border=True):
        st.markdown("### Planlama Girdileri")
        st.markdown(f"Seçilen ürüne ait son satış kaydı: **{son_yil} Yılı, {son_ay}. Ay**")
        
        st.info(f"""
        **Tarihsel Satış Göstergeleri:**
        * **Son Ay Satış Miktarı (t-1):** `{sales_lag_1:,.2f}`
        * **Önceki Ay Satış Miktarı (t-2):** `{sales_lag_2:,.2f}`
        
        *Bu veriler geçmiş satış hareketlerinden otomatik olarak çekilmiştir.*
        """)
        
    # Tahmin Başlat Butonu ve İşlemi
    st.markdown(" ")
    if st.button("Satış ve Stok Planı Oluştur", type="primary", use_container_width=True):
        with st.spinner("Talep projeksiyonu hesaplanıyor, lütfen bekleyin..."):
            try:
                tahmin_satis, is_simulated = predict_demand(df_urun)
                
                # Planlama sonucunun gösterimi
                if is_simulated:
                    st.info("Satış projeksiyonu, tarihsel hareketli ortalamalar ve trend analizi yöntemi kullanılarak hesaplanmıştır.")
                else:
                    st.success("Talep projeksiyonu ve envanter planı başarıyla oluşturuldu.")
                    
                # Harici stok öneri algoritması (produce_stock_recommendation) çağrısı
                ortalama_talep = df_urun['total_sales'].mean()
                nihai_stok_metni = stok_onerisi_uret(secilen_urun, tahmin_satis, ortalama_talep, tedarik_suresi)
                
                st.markdown("### Planlama ve Analiz Sonuçları")
                
                # 1. Plotly İnteraktif Grafik Çizimi
                import plotly.graph_objects as go
                
                df_plot = df_urun.copy().sort_values(by=['year', 'month']).reset_index(drop=True)
                df_plot['tarih'] = df_plot['year'].astype(str) + '-' + df_plot['month'].astype(str).str.zfill(2)
                
                fig = go.Figure()
                
                # Geçmiş veriler
                fig.add_trace(go.Scatter(
                    x=df_plot['tarih'],
                    y=df_plot['total_sales'],
                    mode='lines+markers',
                    name='Tarihsel Satışlar',
                    line=dict(color='#8B5CF6', width=3), # Glowing violet line
                    marker=dict(size=5, color='#8B5CF6')
                ))
                
                # Son noktadan tahmin noktasına bağlantı
                son_tarih = df_plot['tarih'].iloc[-1]
                son_satis = df_plot['total_sales'].iloc[-1]
                tahmin_tarih = f"{tahmin_yil}-{str(tahmin_ay).zfill(2)}"
                
                fig.add_trace(go.Scatter(
                    x=[son_tarih, tahmin_tarih],
                    y=[son_satis, tahmin_satis],
                    mode='lines+markers',
                    name='Talep Projeksiyonu',
                    line=dict(color='#C084FC', width=3, dash='dash'), # Glowing dashed purple line
                    marker=dict(color='#C084FC', size=8, symbol='circle')
                ))
                
                # Plotly şablonu ve arka plan rengi
                plotly_template = "plotly_dark"
                plot_bg = "rgba(0,0,0,0)" # Şeffaf arka plan
                
                fig.update_layout(
                    title=dict(
                        text=f"{secilen_urun} Satış Trendi ve Talep Projeksiyonu",
                        font=dict(size=14, family="Inter, sans-serif", color='#F3F4F6')
                    ),
                    xaxis_title="Dönem (Yıl-Ay)",
                    yaxis_title="Miktar (Adet)",
                    template=plotly_template,
                    paper_bgcolor=plot_bg,
                    plot_bgcolor=plot_bg,
                    hovermode="x unified",
                    height=400,
                    margin=dict(l=40, r=40, t=50, b=40),
                    legend=dict(orientation="h", y=1.1, x=0.5, xanchor="center")
                )
                
                fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='rgba(139, 92, 246, 0.05)', zeroline=False)
                fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='rgba(139, 92, 246, 0.05)', zeroline=False)
                
                st.plotly_chart(fig, use_container_width=True)
                
                # 2. Vurgulu Stok Öneri UI Kartı
                st.markdown(f"""
                    <div class="stok-karti" style="
                        padding: 20px; 
                        border-radius: 8px;
                        margin-top: 15px;
                        margin-bottom: 20px;
                    ">
                        <h4 style="margin: 0 0 10px 0; color: #059669; font-family: Inter, sans-serif; font-weight: 600;">Envanter Planlama Önerisi</h4>
                        <p style="margin: 0; font-size: 17px; font-weight: 500; font-family: Inter, sans-serif;">
                            {nihai_stok_metni}
                        </p>
                        <hr style="margin: 10px 0; border: 0; border-top: 1px solid rgba(128,128,128,0.2);">
                        <small style="color: gray;">
                            *Bu envanter önerisi; geçmiş dönem satış ortalamaları, hedeflenen dönem projeksiyonları ve belirtilen tedarik süresi ({tedarik_suresi} ay) dikkate alınarak hesaplanmıştır.
                        </small>
                    </div>
                """, unsafe_allow_html=True)
                
            except Exception as e:
                st.error(f"Tahmin işlemi sırasında bir hata oluştu: {e}")
            
    st.markdown("---")
    st.info("Sistem entegrasyonu ve envanter planlama modülü aktif durumdadır. İlgili modüller arasında geçiş yapmak için sol menüyü kullanabilirsiniz.")