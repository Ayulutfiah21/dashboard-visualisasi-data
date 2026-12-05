import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import warnings
warnings.filterwarnings('ignore')

# ==================== 1. KONFIGURASI ====================
st.set_page_config(page_title="EraPhone Cockpit", layout="wide")

# ==================== 2. SENJATA PAMUNGKAS CSS ====================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    
    /* KUNCI UTAMA: Paksa variabel Streamlit jadi gelap, background jadi terang */
    :root, .stApp {
        --text-color: #0F172A !important;
        --background-color: #F8FAFC !important;
        --secondary-background-color: #FFFFFF !important;
        font-family: 'Inter', sans-serif !important;
    }
    
    /* Paksa semua teks menjadi gelap */
    * { color: #0F172A !important; }
    
    /* Paksa background kontainer Streamlit */
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        background-color: #F8FAFC !important;
    }
    
    .block-container { padding-top: 2rem !important; padding-bottom: 3rem !important; max-width: 1450px; }
    #MainMenu, footer, header { visibility: hidden; }

    /* KPI Grid */
    .kpi-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin-bottom: 24px; }
    .kpi-card {
        background: #FFFFFF !important; border-radius: 12px; padding: 20px;
        border: 1px solid #E2E8F0; border-left: 4px solid #E30613;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    }
    .kpi-title { font-size: 12px; font-weight: 600; color: #64748B !important; text-transform: uppercase; }
    .kpi-value { font-size: 28px; font-weight: 800; margin: 8px 0; }
    .kpi-desc { font-size: 13px; font-weight: 500; color: #10B981 !important; }

    /* Section Titles */
    .section-title { font-size: 20px; font-weight: 700; margin: 2rem 0 1rem 0; padding-bottom: 10px; border-bottom: 2px solid #E2E8F0; display: flex; align-items: center; gap: 8px; }
    .section-title::before { content: ''; display: inline-block; width: 4px; height: 20px; background: #E30613; border-radius: 2px; }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] { gap: 4px; border-bottom: 1px solid #E2E8F0; }
    .stTabs [data-baseweb="tab"] { background: transparent; border: none; padding: 8px 16px; font-weight: 600; }
    .stTabs [aria-selected="true"] { background-color: #F1F5F9 !important; color: #E30613 !important; }
</style>
""", unsafe_allow_html=True)

# ==================== 3. LOAD DATA ====================
@st.cache_data
def load_all_data():
    files = {
        'tx': 'df_analysis.csv', 'top_prod': 'produk_kelas_A.csv',
        'mid_prod': 'produk_kelas_B.csv', 'low_prod': 'produk_kelas_C.csv',
        'bundles': 'decision_bundling.csv', 'cross_sell': 'decision_cross_selling.csv',
        'priority': 'decision_priority_action.csv', 'hist': 'time_series_revenue_actual.csv',
        'fc': 'time_series_revenue_forecast.csv'
    }
    data = {}
    for k, f in files.items():
        try: data[k] = pd.read_csv(f)
        except: data[k] = pd.DataFrame()
    return data

data = load_all_data()
tx_df = data['tx']

# ==================== 4. SIDEBAR ====================
with st.sidebar:
    st.markdown("### ⚙️ Control Panel")
    if not tx_df.empty and 'brand' in tx_df.columns:
        brands = ["Semua Brand"] + sorted(tx_df['brand'].dropna().unique().tolist())
        selected_brand = st.multiselect("Filter Merek", brands, default=["Semua Brand"])
        if "Semua Brand" not in selected_brand and selected_brand:
            tx_df = tx_df[tx_df['brand'].isin(selected_brand)]
    
    st.markdown("---")
    st.markdown("### 🔮 Simulasi Bisnis")
    growth = st.slider("Target Pertumbuhan (%)", -20, 50, 5)
    basket = st.slider("Kenaikan Belanja (%)", 0, 30, 10)
    price = st.slider("Penyesuaian Harga (%)", -10, 20, 0)
    multiplier = (1 + (growth/100)) * (1 + (basket/100)) * (1 + (price/100))
    st.metric("Faktor Pengali", f"{multiplier:.2f}x")

# ==================== 5. HEADER & KPI ====================
st.markdown("""
<div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #E2E8F0; padding-bottom: 1.5rem; margin-bottom: 1rem;">
    <div>
        <h1 style="font-size: 32px; font-weight: 800; margin: 0;">EraPhone Intelligence</h1>
        <p style="font-size: 14px; margin-top: 4px;">Executive Cockpit & Decision Support</p>
    </div>
</div>
""", unsafe_allow_html=True)

total_rev = tx_df['total_value'].sum() if not tx_df.empty else 0
total_tx = len(tx_df) if not tx_df.empty else 0
total_prod = tx_df['nama_barang'].nunique() if not tx_df.empty else 0
avg_basket = total_rev / total_tx if total_tx > 0 else 0
total_brands = tx_df['brand'].nunique() if not tx_df.empty else 0

rev_str = f"Rp {total_rev/1_000_000_000:,.2f} M" if total_rev >= 1_000_000_000 else f"Rp {total_rev/1_000_000:,.1f} Jt"
basket_str = f"Rp {avg_basket/1_000:,.0f} K"

st.markdown(f"""
<div class="kpi-grid">
    <div class="kpi-card"><div class="kpi-title">Total Pendapatan</div><div class="kpi-value">{rev_str}</div><div class="kpi-desc">▲ Pendapatan Kotor</div></div>
    <div class="kpi-card"><div class="kpi-title">Total Transaksi</div><div class="kpi-value">{total_tx:,}</div><div class="kpi-desc">Struk berhasil</div></div>
    <div class="kpi-card"><div class="kpi-title">Rata-rata Belanja</div><div class="kpi-value">{basket_str}</div><div class="kpi-desc">Per transaksi</div></div>
    <div class="kpi-card"><div class="kpi-title">Produk & Merek</div><div class="kpi-value">{total_prod} / {total_brands}</div><div class="kpi-desc">SKU / Brand</div></div>
</div>
""", unsafe_allow_html=True)

# ==================== 6. TIME SERIES ====================
st.markdown('<div class="section-title">Proyeksi Pendapatan & Simulasi</div>', unsafe_allow_html=True)

hist_df = data['hist']
fc_df = data['fc']

if not fc_df.empty and 'forecast_revenue' in fc_df.columns:
    fc_df['simulated'] = fc_df['forecast_revenue'] * multiplier
    fig_sim = go.Figure()
    
    if not hist_df.empty:
        fig_sim.add_trace(go.Scatter(x=pd.to_datetime(hist_df['tanggal_order']), y=hist_df['revenue'], name='Historis', mode='lines', line=dict(color='#1E293B', width=2.5)))
    
    if 'lower_ci' in fc_df.columns and 'upper_ci' in fc_df.columns:
        fig_sim.add_trace(go.Scatter(
            x=pd.concat([pd.to_datetime(fc_df['tanggal']), pd.to_datetime(fc_df['tanggal'])[::-1]]),
            y=pd.concat([fc_df['upper_ci'] * multiplier, (fc_df['lower_ci'] * multiplier)[::-1]]),
            fill='toself', fillcolor='rgba(227, 6, 19, 0.1)', line=dict(color='rgba(255,255,255,0)'), name='Batas Keyakinan', hoverinfo='skip'
        ))
    
    fig_sim.add_trace(go.Scatter(x=pd.to_datetime(fc_df['tanggal']), y=fc_df['forecast_revenue'], name='Prediksi Awal', mode='lines', line=dict(color='#94A3B8', width=2, dash='dot')))
    fig_sim.add_trace(go.Scatter(x=pd.to_datetime(fc_df['tanggal']), y=fc_df['simulated'], name='Hasil Simulasi', mode='lines+markers', line=dict(color='#E30613', width=3), marker=dict(size=8)))
    
    fig_sim.update_layout(
        template="plotly_white", margin=dict(l=0, r=0, t=10, b=0), height=350, hovermode='x unified', 
        legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1, font=dict(color='#1E293B'))
        # TIDAK ADA plot_bgcolor DI SINI AGAR MENGIKUTI CSS PUTIH
    )
    st.plotly_chart(fig_sim, use_container_width=True, config={'displayModeBar': False})

# ==================== 7. PRODUCT PORTFOLIO ====================
st.markdown('<div class="section-title">Analisis Portofolio Produk</div>', unsafe_allow_html=True)

tab_a, tab_b, tab_c = st.tabs(["Kelas A (Terlaris)", "Kelas B (Menengah)", "Kelas C (Lambat)"])

def render_abc(df, color):
    if df.empty: return st.info("Data tidak tersedia.")
    c1, c2 = st.columns([2, 1])
    with c1:
        top_10 = df.head(10)
        fig = px.bar(top_10, x='total_value', y='nama_barang', orientation='h', color_discrete_sequence=[color], text='total_value')
        fig.update_traces(texttemplate='Rp %{text:,.0f}', textposition='outside', textfont=dict(color='#1E293B'))
        fig.update_layout(
            template="plotly_white", height=350, margin=dict(l=0, r=0, t=0, b=0), 
            yaxis=dict(categoryorder='total ascending', title=''), xaxis=dict(title='')
        )
        st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})
    with c2:
        fig_pie = px.pie(df.head(5), values='total_value', names='nama_barang', hole=0.6, color_discrete_sequence=px.colors.sequential.Reds_r)
        fig_pie.update_layout(template="plotly_white", height=350, margin=dict(l=0, r=0, t=0, b=0), showlegend=False)
        fig_pie.update_traces(textposition='inside', textinfo='percent', textfont=dict(color='white', size=14))
        st.plotly_chart(fig_pie, use_container_width=True, config={'displayModeBar': False})

with tab_a: render_abc(data['top_prod'], "#E30613")
with tab_b: render_abc(data['mid_prod'], "#F59E0B")
with tab_c: render_abc(data['low_prod'], "#10B981")

# ==================== 8. ACTION CENTER (AUTO-DETECT) ====================
st.markdown('<div class="section-title">Pusat Aksi & Prioritas</div>', unsafe_allow_html=True)

priority_df = data['priority']
if not priority_df.empty:
    # Jika file terbaca, kita ambil kolom pertama sebagai judul dan kolom kedua sebagai deskripsi
    # Ini akan menyesuaikan dengan format CSV apapun yang Anda miliki
    c1_name = priority_df.columns[0]
    c2_name = priority_df.columns[1] if len(priority_df.columns) > 1 else None
    
    cols = st.columns(3)
    for idx, (_, row) in enumerate(priority_df.head(3).iterrows()):
        title_text = str(row[c1_name])[:60] + "..."
        desc_text = str(row[c2_name])[:100] + "..." if c2_name else ""
        
        with cols[idx % 3]:
            st.markdown(f"""
            <div style="background: white; border-radius: 12px; padding: 20px; border-top: 4px solid #E30613; box-shadow: 0 4px 6px rgba(0,0,0,0.05); height: 100%;">
                <div style="font-size: 11px; font-weight: 800; color: #E30613; text-transform: uppercase; margin-bottom: 8px;">Rekomendasi Aksi</div>
                <div style="font-size: 14px; font-weight: 600; margin-bottom: 8px;">{title_text}</div>
                <div style="font-size: 13px; color: #64748B;">{desc_text}</div>
            </div>
            """, unsafe_allow_html=True)
else:
    st.error("File `decision_priority_action.csv` tidak ditemukan di folder.")

# ==================== 9. STRATEGI BUNDLING ====================
st.markdown('<div class="section-title">Peluang Penjualan Tambahan</div>', unsafe_allow_html=True)

bi_tab1, bi_tab2 = st.tabs(["Bundling", "Cross-Selling"])

def render_recs(df, title):
    if df.empty: return st.info(f"Data {title} tidak tersedia.")
    top = df.head(4)
    cols = st.columns(2)
    for idx, (_, row) in enumerate(top.iterrows()):
        ant = str(row.get('antecedents', ''))[:35]
        con = str(row.get('consequents', ''))[:35]
        lift = row.get('lift', 0)
        
        with cols[idx % 2]:
            st.markdown(f"""
            <div style="background: white; border-radius: 10px; padding: 16px; margin-bottom: 12px; border-left: 4px solid #E30613; box-shadow: 0 1px 3px rgba(0,0,0,0.05);">
                <div style="display: flex; justify-content: space-between;">
                    <div style="font-size: 13px; font-weight: 700;">Beli: {ant}...</div>
                    <div style="background: #FEF2F2; color: #E30613; padding: 2px 6px; border-radius: 4px; font-size: 11px; font-weight: 700;">{lift:.1f}x</div>
                </div>
                <div style="font-size: 13px; font-weight: 600; color: #10B981; margin-top: 8px;">➔ Tawarkan: {con}...</div>
            </div>
            """, unsafe_allow_html=True)

with bi_tab1: render_recs(data['bundles'], "Bundling")
with bi_tab2: render_recs(data['cross_sell'], "Cross-Selling")