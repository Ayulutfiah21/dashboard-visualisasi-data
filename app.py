import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import warnings
warnings.filterwarnings('ignore')

# ==================== 1. KONFIGURASI & PAKSA LIGHT MODE ====================
st.set_page_config(page_title="EraPhone Intelligence", layout="wide", initial_sidebar_state="expanded")

# KUNCI TEMA PLOTLY
PLOTLY_TEMPLATE = "plotly_white"

# ==================== 2. CUSTOM CSS (KUNCI KONTRAS TOTAL) ====================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    
    /* Paksa Background Terang & Teks Gelap Global */
    html, body, [class*="css"], .stApp, .main {
        font-family: 'Inter', sans-serif !important; 
        background-color: #F8FAFC !important; 
        color: #1E293B !important;
    }
    
    /* KUNCI SEMUA TEKS DI STREAMLIT (Termasuk Label Slider & Metric) */
    h1, h2, h3, h4, h5, h6, p, span, label, div, .stMarkdown {
        color: #1E293B !important;
    }
    
    /* Khusus Label Slider (Teks di atas dan angka) */
    .stSlider label, .stSlider div[data-testid="stMarkdownContainer"] p {
        color: #1E293B !important;
        font-weight: 600 !important;
    }
    
    .block-container { padding-top: 2rem !important; padding-bottom: 3rem !important; max-width: 1400px; }
    #MainMenu, footer, header { visibility: hidden; }

    /* ==================== KPI CARDS ==================== */
    .kpi-card {
        background: #FFFFFF !important;
        border-radius: 12px;
        padding: 20px;
        border: 1px solid #E2E8F0;
        border-left: 4px solid #E30613;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
        height: 100%;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }
    .kpi-title { font-size: 12px; font-weight: 600; color: #64748B !important; text-transform: uppercase; margin-bottom: 8px; }
    .kpi-value { font-size: 26px; font-weight: 800; color: #0F172A !important; margin: 0; }
    .kpi-desc { font-size: 12px; font-weight: 500; color: #10B981 !important; margin-top: 8px; }
    
    /* ==================== SECTION HEADERS ==================== */
    .section-title {
        font-size: 20px; font-weight: 700; color: #0F172A !important;
        margin: 2.5rem 0 1.5rem 0; padding-bottom: 10px;
        border-bottom: 2px solid #E2E8F0;
        display: flex; align-items: center; gap: 8px;
    }
    .section-title::before {
        content: ''; display: inline-block; width: 4px; height: 20px; background: #E30613; border-radius: 2px;
    }

    /* ==================== SIMULATOR PANEL ==================== */
    .sim-box {
        background: #FFFFFF !important; border: 1px solid #E2E8F0; border-radius: 12px;
        padding: 20px; box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    }
    
    /* ==================== TABS ==================== */
    .stTabs [data-baseweb="tab-list"] { gap: 4px; border-bottom: 1px solid #E2E8F0; padding-bottom: 4px; }
    .stTabs [data-baseweb="tab"] {
        background-color: transparent; border: none; padding: 8px 16px; 
        color: #64748B !important; font-weight: 600; border-radius: 6px;
    }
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
    st.markdown("### Filter Data")
    if not tx_df.empty and 'brand' in tx_df.columns:
        brands = ["Semua Brand"] + sorted(tx_df['brand'].dropna().unique().tolist())
        selected_brand = st.multiselect("Pilih Brand", brands, default=["Semua Brand"])
        if "Semua Brand" not in selected_brand and selected_brand:
            tx_df = tx_df[tx_df['brand'].isin(selected_brand)]
    st.caption("EraPhone Intelligence Suite v6.0")

# ==================== 5. HEADER ====================
st.markdown("""
<div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #E2E8F0; padding-bottom: 1.5rem; margin-bottom: 2rem;">
    <div>
        <h1 style="font-size: 32px; font-weight: 800; color: #0F172A; margin: 0;">EraPhone Intelligence</h1>
        <p style="font-size: 14px; color: #64748B; margin-top: 4px;">Advanced Business Intelligence & Decision Support</p>
    </div>
</div>
""", unsafe_allow_html=True)

# ==================== 6. KPI CARDS ====================
total_rev = tx_df['total_value'].sum() if not tx_df.empty else 0
total_tx = len(tx_df) if not tx_df.empty else 0
avg_tx = total_rev / total_tx if total_tx > 0 else 0
top_brand = tx_df.groupby('brand')['total_value'].sum().idxmax() if not tx_df.empty else "N/A"

col1, col2, col3, col4 = st.columns(4)
with col1: st.markdown(f'<div class="kpi-card"><div class="kpi-title">Total Revenue</div><div class="kpi-value">Rp {total_rev/1_000_000_000:,.2f} M</div><div class="kpi-desc">▲ Stabil</div></div>', unsafe_allow_html=True)
with col2: st.markdown(f'<div class="kpi-card"><div class="kpi-title">Total Transaksi</div><div class="kpi-value">{total_tx:,}</div><div class="kpi-desc">Transaksi Sukses</div></div>', unsafe_allow_html=True)
with col3: st.markdown(f'<div class="kpi-card"><div class="kpi-title">Rata-rata Transaksi</div><div class="kpi-value">Rp {avg_tx/1_000:,.0f} K</div><div class="kpi-desc">Basket Size</div></div>', unsafe_allow_html=True)
with col4: st.markdown(f'<div class="kpi-card"><div class="kpi-title">Top Brand</div><div class="kpi-value">{top_brand}</div><div class="kpi-desc">Berdasarkan Revenue</div></div>', unsafe_allow_html=True)

# ==================== 7. SCENARIO SIMULATOR ====================
st.markdown('<div class="section-title">Scenario Simulator (What-If Analysis)</div>', unsafe_allow_html=True)

col_sim1, col_sim2 = st.columns([1, 3])

with col_sim1:
    st.markdown('<div class="sim-box">', unsafe_allow_html=True)
    st.markdown("<h4 style='color: #0F172A !important; margin-bottom: 15px;'>Parameter Simulasi</h4>", unsafe_allow_html=True)
    
    growth = st.slider("Asumsi Growth (%)", -20, 50, 5)
    basket = st.slider("Kenaikan Basket Size (%)", 0, 30, 10)
    price = st.slider("Penyesuaian Harga (%)", -10, 20, 0)
    
    multiplier = (1 + (growth/100)) * (1 + (basket/100)) * (1 + (price/100))
    st.markdown("<hr style='margin: 15px 0; border-color: #E2E8F0;'>", unsafe_allow_html=True)
    st.metric("Multiplier", f"{multiplier:.2f}x")
    st.markdown('</div>', unsafe_allow_html=True)

with col_sim2:
    hist_df = data['hist']
    fc_df = data['fc']
    
    if not fc_df.empty and 'forecast_revenue' in fc_df.columns:
        fc_df['simulated'] = fc_df['forecast_revenue'] * multiplier
        
        fig_sim = go.Figure()
        
        # 1. Historis
        if not hist_df.empty:
            fig_sim.add_trace(go.Scatter(
                x=pd.to_datetime(hist_df['tanggal_order']), y=hist_df['revenue'],
                name='Historis', mode='lines', line=dict(color='#1E293B', width=2.5)
            ))
        
        # 2. Confidence Interval
        if 'lower_ci' in fc_df.columns and 'upper_ci' in fc_df.columns:
            fig_sim.add_trace(go.Scatter(
                x=pd.concat([pd.to_datetime(fc_df['tanggal']), pd.to_datetime(fc_df['tanggal'])[::-1]]),
                y=pd.concat([fc_df['upper_ci'] * multiplier, (fc_df['lower_ci'] * multiplier)[::-1]]),
                fill='toself', fillcolor='rgba(148, 163, 184, 0.2)',
                line=dict(color='rgba(255,255,255,0)'),
                name='Batas Atas/Bawah', hoverinfo='skip'
            ))
        
        # 3. Baseline
        fig_sim.add_trace(go.Scatter(
            x=pd.to_datetime(fc_df['tanggal']), y=fc_df['forecast_revenue'],
            name='Baseline', mode='lines', line=dict(color='#94A3B8', width=2, dash='dot')
        ))
        
        # 4. Simulasi
        fig_sim.add_trace(go.Scatter(
            x=pd.to_datetime(fc_df['tanggal']), y=fc_df['simulated'],
            name='Simulasi', mode='lines+markers', line=dict(color='#E30613', width=3),
            marker=dict(size=8)
        ))
        
        fig_sim.update_layout(
            template=PLOTLY_TEMPLATE,
            margin=dict(l=0, r=0, t=10, b=0), height=400,
            plot_bgcolor='white', paper_bgcolor='white',
            hovermode='x unified',
            # KUNCI WARNA LEGEND AGAR SELALU GELAP
            legend=dict(
                orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1,
                font=dict(color='#1E293B', size=12) 
            ),
            # KUNCI WARNA SUMBU X DAN Y
            xaxis=dict(tickfont=dict(color='#475569'), title_font=dict(color='#475569')),
            yaxis=dict(tickfont=dict(color='#475569'), title_font=dict(color='#475569'))
        )
        st.plotly_chart(fig_sim, use_container_width=True, config={'displayModeBar': False})
    else:
        st.error("Data Forecast tidak valid.")

# ==================== 8. PRODUCT PORTFOLIO ====================
st.markdown('<div class="section-title">Product Portfolio Analysis</div>', unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(["Class A", "Class B", "Class C"])

def render_portfolio(df, color):
    if df.empty: return st.info("Data tidak tersedia.")
    
    c1, c2 = st.columns(2)
    
    with c1:
        top5 = df.head(5)
        fig = px.bar(top5, x='total_value', y='nama_barang', orientation='h', text='total_value')
        fig.update_traces(
            marker_color=color, 
            texttemplate='%{text:,.0f}', 
            textposition='inside', 
            insidetextanchor='middle',
            textfont=dict(color='white', size=12)
        )
        fig.update_layout(
            template=PLOTLY_TEMPLATE,
            margin=dict(l=0, r=0, t=10, b=0), height=300,
            plot_bgcolor='white', paper_bgcolor='white',
            yaxis=dict(title='', tickfont=dict(color='#334155', size=12)),
            xaxis=dict(title='', showgrid=True, gridcolor='#E2E8F0', tickfont=dict(color='#334155'))
        )
        st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})
        
    with c2:
        fig_pie = px.pie(df.head(5), values='total_value', names='nama_barang', hole=0.6, color_discrete_sequence=px.colors.sequential.Reds_r)
        fig_pie.update_layout(
            template=PLOTLY_TEMPLATE,
            margin=dict(l=0, r=0, t=10, b=0), height=300,
            showlegend=False, plot_bgcolor='white', paper_bgcolor='white'
        )
        fig_pie.update_traces(
            textposition='inside', textinfo='percent', 
            textfont=dict(color='white', size=14),
            marker=dict(line=dict(color='#FFFFFF', width=2)) # Garis putih antar irisan
        )
        st.plotly_chart(fig_pie, use_container_width=True, config={'displayModeBar': False})

with tab1: render_portfolio(data['top_prod'], "#E30613")
with tab2: render_portfolio(data['mid_prod'], "#F59E0B")
with tab3: render_portfolio(data['low_prod'], "#10B981")