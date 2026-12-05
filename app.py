import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import warnings
warnings.filterwarnings('ignore')

# ==================== 1. KONFIGURASI & TEMA ====================
st.set_page_config(page_title="EraPhone Executive Cockpit", layout="wide")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    
    /* Paksa Terang & Font */
    html, body, [class*="css"] { font-family: 'Inter', sans-serif !important; background-color: #F8FAFC !important; }
    .stApp { background-color: #F8FAFC !important; }
    h1, h2, h3, h4, h5, h6, p, span, label, div { color: #0F172A !important; }
    .block-container { padding-top: 2rem !important; padding-bottom: 3rem !important; max-width: 1450px; }
    #MainMenu, footer, header { visibility: hidden; }

    /* KPI Grid Anti-Terpotong */
    .kpi-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin-bottom: 24px; }
    .kpi-card {
        background: #FFFFFF; border-radius: 12px; padding: 20px;
        border: 1px solid #E2E8F0; border-left: 4px solid #E30613;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
        display: flex; flex-direction: column; justify-content: space-between;
    }
    .kpi-title { font-size: 12px; font-weight: 600; color: #64748B !important; text-transform: uppercase; margin-bottom: 8px; }
    .kpi-value { font-size: 28px; font-weight: 800; color: #0F172A !important; margin: 0; line-height: 1.2; }
    .kpi-desc { font-size: 13px; font-weight: 500; color: #10B981 !important; margin-top: 8px; }

    /* Section Titles */
    .section-title { font-size: 20px; font-weight: 700; color: #0F172A !important; margin: 2rem 0 1rem 0; padding-bottom: 10px; border-bottom: 2px solid #E2E8F0; display: flex; align-items: center; gap: 8px; }
    .section-title::before { content: ''; display: inline-block; width: 4px; height: 20px; background: #E30613; border-radius: 2px; }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] { gap: 4px; border-bottom: 1px solid #E2E8F0; padding-bottom: 4px; }
    .stTabs [data-baseweb="tab"] { background-color: transparent; border: none; padding: 8px 16px; color: #64748B !important; font-weight: 600; border-radius: 6px; }
    .stTabs [aria-selected="true"] { background-color: #F1F5F9 !important; color: #E30613 !important; }
</style>
""", unsafe_allow_html=True)

# ==================== 2. LOAD DATA (9 CSV) ====================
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

# ==================== 3. SIDEBAR (FILTER & SIMULATOR) ====================
with st.sidebar:
    st.markdown("### ⚙️ Control Panel")
    
    # Filter Brand
    if not tx_df.empty and 'brand' in tx_df.columns:
        brands = ["Semua Brand"] + sorted(tx_df['brand'].dropna().unique().tolist())
        selected_brand = st.multiselect("Filter Merek", brands, default=["Semua Brand"])
        if "Semua Brand" not in selected_brand and selected_brand:
            tx_df = tx_df[tx_df['brand'].isin(selected_brand)]
    
    st.markdown("---")
    st.markdown("### 🔮 Simulasi Bisnis")
    st.info("Geser untuk melihat dampak strategi pada proyeksi pendapatan.")
    
    growth = st.slider("Target Pertumbuhan (%)", -20, 50, 5)
    basket = st.slider("Kenaikan Belanja/Transaksi (%)", 0, 30, 10)
    price = st.slider("Penyesuaian Harga (%)", -10, 20, 0)
    
    multiplier = (1 + (growth/100)) * (1 + (basket/100)) * (1 + (price/100))
    st.metric("Faktor Pengali Skenario", f"{multiplier:.2f}x")

# ==================== 4. HEADER ====================
st.markdown("""
<div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #E2E8F0; padding-bottom: 1.5rem; margin-bottom: 1rem;">
    <div>
        <h1 style="font-size: 32px; font-weight: 800; color: #0F172A; margin: 0;">EraPhone Intelligence</h1>
        <p style="font-size: 14px; color: #64748B; margin-top: 4px;">Executive Cockpit & Decision Support</p>
    </div>
</div>
""", unsafe_allow_html=True)

# ==================== 5. KPI CARDS (DARI DF_ANALYSIS) ====================
st.markdown('<div class="section-title">Ringkasan Kinerja Utama</div>', unsafe_allow_html=True)

total_rev = tx_df['total_value'].sum() if not tx_df.empty else 0
total_tx = len(tx_df) if not tx_df.empty else 0
total_prod = tx_df['nama_barang'].nunique() if not tx_df.empty else 0
avg_basket = total_rev / total_tx if total_tx > 0 else 0
total_brands = tx_df['brand'].nunique() if not tx_df.empty else 0

rev_str = f"Rp {total_rev/1_000_000_000:,.2f} M" if total_rev >= 1_000_000_000 else f"Rp {total_rev/1_000_000:,.1f} Jt"
basket_str = f"Rp {avg_basket/1_000:,.0f} K"

st.markdown(f"""
<div class="kpi-grid">
    <div class="kpi-card">
        <div class="kpi-title">Total Pendapatan</div>
        <div class="kpi-value">{rev_str}</div>
        <div class="kpi-desc">▲ Pendapatan Kotor</div>
    </div>
    <div class="kpi-card">
        <div class="kpi-title">Total Transaksi</div>
        <div class="kpi-value">{total_tx:,}</div>
        <div class="kpi-desc">Struk berhasil</div>
    </div>
    <div class="kpi-card">
        <div class="kpi-title">Rata-rata Belanja</div>
        <div class="kpi-value">{basket_str}</div>
        <div class="kpi-desc">Per transaksi</div>
    </div>
    <div class="kpi-card">
        <div class="kpi-title">Produk & Merek</div>
        <div class="kpi-value">{total_prod} / {total_brands}</div>
        <div class="kpi-desc">SKU / Brand Aktif</div>
    </div>
</div>
""", unsafe_allow_html=True)

# ==================== 6. TREN PENDAPATAN & SIMULASI (DARI HIST & FC) ====================
st.markdown('<div class="section-title">Proyeksi Pendapatan & Simulasi</div>', unsafe_allow_html=True)

hist_df = data['hist']
fc_df = data['fc']

if not fc_df.empty and 'forecast_revenue' in fc_df.columns:
    fc_df['simulated'] = fc_df['forecast_revenue'] * multiplier
    
    fig_sim = go.Figure()
    # 1. Historis
    if not hist_df.empty:
        fig_sim.add_trace(go.Scatter(x=pd.to_datetime(hist_df['tanggal_order']), y=hist_df['revenue'], name='Historis', mode='lines', line=dict(color='#1E293B', width=2.5)))
    
    # 2. Confidence Interval
    if 'lower_ci' in fc_df.columns and 'upper_ci' in fc_df.columns:
        fig_sim.add_trace(go.Scatter(
            x=pd.concat([pd.to_datetime(fc_df['tanggal']), pd.to_datetime(fc_df['tanggal'])[::-1]]),
            y=pd.concat([fc_df['upper_ci'] * multiplier, (fc_df['lower_ci'] * multiplier)[::-1]]),
            fill='toself', fillcolor='rgba(148, 163, 184, 0.2)', line=dict(color='rgba(255,255,255,0)'), name='Batas Keyakinan', hoverinfo='skip'
        ))
    
    # 3. Baseline & Simulasi
    fig_sim.add_trace(go.Scatter(x=pd.to_datetime(fc_df['tanggal']), y=fc_df['forecast_revenue'], name='Prediksi Awal', mode='lines', line=dict(color='#94A3B8', width=2, dash='dot')))
    fig_sim.add_trace(go.Scatter(x=pd.to_datetime(fc_df['tanggal']), y=fc_df['simulated'], name='Hasil Simulasi', mode='lines+markers', line=dict(color='#E30613', width=3), marker=dict(size=8)))
    
    fig_sim.update_layout(template="plotly_white", margin=dict(l=0, r=0, t=10, b=0), height=350, hovermode='x unified', legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1, font=dict(color='#1E293B')))
    st.plotly_chart(fig_sim, use_container_width=True, config={'displayModeBar': False})

# ==================== 7. PRODUCT PORTFOLIO (DARI PRODUK KELAS A, B, C) ====================
st.markdown('<div class="section-title">Analisis Portofolio Produk (Pareto ABC)</div>', unsafe_allow_html=True)

tab_a, tab_b, tab_c = st.tabs(["Produk Terlaris (Kelas A)", "Produk Menengah (Kelas B)", "Produk Lambat (Kelas C)"])

def render_abc(df, color, desc):
    if df.empty: return st.info("Data tidak tersedia.")
    
    # Info Box
    st.markdown(f"<div style='background: white; padding: 12px; border-radius: 8px; border-left: 4px solid {color}; margin-bottom: 16px;'><b>Insight:</b> {desc}</div>", unsafe_allow_html=True)
    
    c1, c2 = st.columns([2, 1])
    with c1:
        # Horizontal Bar Chart (Mudah dibaca untuk nama produk panjang)
        top_10 = df.head(10)
        fig = px.bar(top_10, x='total_value', y='nama_barang', orientation='h', color_discrete_sequence=[color], text='total_value')
        fig.update_traces(texttemplate='Rp %{text:,.0f}', textposition='outside')
        fig.update_layout(template="plotly_white", height=350, margin=dict(l=0, r=0, t=0, b=0), yaxis=dict(categoryorder='total ascending', title=''), xaxis=dict(title='Pendapatan', showgrid=True, gridcolor='#E2E8F0'))
        st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})
    with c2:
        # Donut Chart (Proporsi)
        fig_pie = px.pie(df.head(5), values='total_value', names='nama_barang', hole=0.6, color_discrete_sequence=px.colors.sequential.Reds_r)
        fig_pie.update_layout(template="plotly_white", height=350, margin=dict(l=0, r=0, t=0, b=0), showlegend=False)
        fig_pie.update_traces(textposition='inside', textinfo='percent', textfont=dict(color='white'))
        st.plotly_chart(fig_pie, use_container_width=True, config={'displayModeBar': False})

with tab_a: 
    render_abc(data['top_prod'], "#E30613", "Menghasilkan mayoritas pendapatan. Fokus pada ketersediaan stok dan promosi eksklusif.")
with tab_b: 
    render_abc(data['mid_prod'], "#F59E0B", "Potensi pertumbuhan. Dorong penjualan melalui bundling dengan produk Kelas A.")
with tab_c: 
    render_abc(data['low_prod'], "#10B981", "Perputaran lambat. Pertimbangkan diskon atau hentikan pembelian stok.")

# ==================== 8. ACTION CENTER (DARI DECISION PRIORITY) ====================
st.markdown('<div class="section-title">Pusat Aksi & Prioritas (Action Center)</div>', unsafe_allow_html=True)

priority_df = data['priority']
if not priority_df.empty:
    # Asumsi kolom: priority (High/Medium/Low), action, impact
    # Jika nama kolom berbeda, kita tampilkan secara dinamis per baris
    cols = st.columns(3)
    for idx, row in priority_df.head(3).iterrows():
        # Warna berdasarkan prioritas (jika ada kolom 'priority' atau 'execution_priority')
        p_level = str(row.get('priority', row.get('execution_priority', 'High'))).lower()
        color = "#E30613" if "high" in p_level else "#F59E0B" if "med" in p_level else "#10B981"
        
        with cols[idx % 3]:
            st.markdown(f"""
            <div style="background: white; border-radius: 12px; padding: 20px; border-top: 4px solid {color}; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05); height: 100%;">
                <div style="font-size: 11px; font-weight: 800; color: {color}; text-transform: uppercase; margin-bottom: 8px;">Prioritas: {p_level.upper()}</div>
                <div style="font-size: 14px; font-weight: 600; color: #0F172A; margin-bottom: 8px;">{row.get('action', row.get('antecedents', 'Aksi'))}</div>
                <div style="font-size: 13px; color: #64748B;">{row.get('reason', row.get('consequents', 'Detail rekomendasi'))}</div>
            </div>
            """, unsafe_allow_html=True)
else:
    st.info("Data Pusat Aksi tidak tersedia.")

# ==================== 9. STRATEGI BUNDLING & CROSS-SELLING ====================
st.markdown('<div class="section-title">Peluang Penjualan Tambahan</div>', unsafe_allow_html=True)

bi_tab1, bi_tab2 = st.tabs(["Strategi Bundling (Paket)", "Peluang Cross-Selling (Tambah Barang)"])

def render_recs(df, title):
    if df.empty: return st.info(f"Data {title} tidak tersedia.")
    top = df.sort_values('business_score', ascending=False).head(4) if 'business_score' in df.columns else df.head(4)
    
    cols = st.columns(2)
    for idx, row in top.iterrows():
        ant = str(row.get('antecedents', ''))
        con = str(row.get('consequents', ''))
        lift = row.get('lift', 0)
        
        with cols[idx % 2]:
            st.markdown(f"""
            <div style="background: white; border-radius: 10px; padding: 16px; margin-bottom: 12px; border-left: 4px solid #E30613; box-shadow: 0 1px 3px rgba(0,0,0,0.05);">
                <div style="display: flex; justify-content: space-between; align-items: start;">
                    <div style="font-size: 13px; font-weight: 700; color: #0F172A; margin-bottom: 6px;">Beli: {ant[:30]}...</div>
                    <div style="background: #FEF2F2; color: #E30613; padding: 2px 6px; border-radius: 4px; font-size: 11px; font-weight: 700;">{lift:.1f}x</div>
                </div>
                <div style="font-size: 13px; font-weight: 600; color: #10B981; margin-bottom: 8px;">➔ Tawarkan: {con[:30]}...</div>
                <div style="font-size: 11px; color: #64748B;">Strategi: {row.get('business_strategy', 'N/A')} | Prioritas: {row.get('execution_priority', 'N/A')}</div>
            </div>
            """, unsafe_allow_html=True)

with bi_tab1: render_recs(data['bundles'], "Bundling")
with bi_tab2: render_recs(data['cross_sell'], "Cross-Selling")