import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import warnings
warnings.filterwarnings('ignore')

# ==================== 1. KONFIGURASI HALAMAN ====================
st.set_page_config(
    page_title="EraPhone Intelligence",
    page_icon="📱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================== 2. CUSTOM CSS (MODERN & CLEAN) ====================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
    .stApp { background-color: #F8FAFC; }
    
    .block-container {
        padding-top: 2rem !important;
        padding-bottom: 3rem !important;
        max-width: 1400px;
    }
    
    #MainMenu, footer, header { visibility: hidden; }
    
    /* Header Dashboard */
    .dash-header {
        display: flex; justify-content: space-between; align-items: flex-end;
        padding-bottom: 1rem; margin-bottom: 2rem; border-bottom: 1px solid #E2E8F0;
    }
    .dash-title { font-size: 28px; font-weight: 800; color: #0F172A; margin: 0; letter-spacing: -0.02em; }
    .dash-subtitle { font-size: 14px; color: #64748B; margin-top: 4px; }
    .badge-red {
        background-color: #E30613; color: white; padding: 6px 12px;
        border-radius: 6px; font-size: 12px; font-weight: 600;
    }
    
    /* KPI Card Modern */
    .kpi-card {
        background: white; border: 1px solid #E2E8F0; border-radius: 12px;
        padding: 20px; box-shadow: 0 1px 3px rgba(0,0,0,0.05);
        transition: all 0.2s ease; height: 100%;
    }
    .kpi-card:hover { border-color: #CBD5E1; box-shadow: 0 4px 6px rgba(0,0,0,0.05); }
    .kpi-label {
        font-size: 12px; font-weight: 600; color: #64748B;
        text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 8px;
    }
    .kpi-value { font-size: 26px; font-weight: 700; color: #0F172A; margin: 0; }
    .kpi-sub { font-size: 12px; color: #64748B; margin-top: 4px; }
    .kpi-sub.positive { color: #10B981; }
    
    /* Section Title */
    .section-title {
        font-size: 18px; font-weight: 700; color: #0F172A;
        margin: 2rem 0 1rem 0; padding-bottom: 8px;
        border-bottom: 2px solid #E30613; display: inline-block;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] { gap: 8px; background-color: transparent; }
    .stTabs [data-baseweb="tab"] {
        background-color: white; border: 1px solid #E2E8F0;
        border-radius: 8px; padding: 8px 16px; color: #64748B;
    }
    .stTabs [aria-selected="true"] {
        background-color: #E30613 !important; color: white !important; border-color: #E30613 !important;
    }
</style>
""", unsafe_allow_html=True)

# ==================== 3. FUNGSI UTILITAS ====================
def format_currency(value):
    if pd.isna(value) or value == 0: return "Rp 0"
    value = float(value)
    if value >= 1_000_000_000: return f"Rp {value/1_000_000_000:,.2f} M"
    elif value >= 1_000_000: return f"Rp {value/1_000_000:,.1f} Jt"
    elif value >= 1_000: return f"Rp {value/1_000:,.0f} K"
    else: return f"Rp {value:,.0f}"

@st.cache_data
def load_data():
    data = {}
    files = {
        'transactions': 'df_analysis.csv',
        'top_products': 'produk_kelas_A.csv',
        'mid_products': 'produk_kelas_B.csv', 
        'low_products': 'produk_kelas_C.csv',
        'bundles': 'decision_bundling.csv',
        'cross_sell': 'decision_cross_selling.csv',
        'sales_history': 'time_series_revenue_actual.csv',
        'sales_forecast': 'time_series_revenue_forecast.csv'
    }
    for key, filename in files.items():
        try:
            data[key] = pd.read_csv(filename)
        except:
            data[key] = pd.DataFrame()
    return data

data = load_data()
tx_df = data['transactions']

# ==================== 4. SIDEBAR FILTER GLOBAL ====================
with st.sidebar:
    st.markdown("### Filter Data")
    if not tx_df.empty and 'brand' in tx_df.columns:
        brands = ["Semua Brand"] + sorted(tx_df['brand'].dropna().unique().tolist())
        selected_brand = st.multiselect("Pilih Brand", options=brands, default=["Semua Brand"])
        
        if "Semua Brand" not in selected_brand and selected_brand:
            tx_df = tx_df[tx_df['brand'].isin(selected_brand)]
    st.markdown("---")
    st.caption("EraPhone BI Suite v6.0")

# ==================== 5. HEADER ====================
st.markdown("""
<div class="dash-header">
    <div>
        <p class="dash-title">EraPhone Intelligence</p>
        <p class="dash-subtitle">Advanced Business Intelligence Dashboard</p>
    </div>
    <div><span class="badge-red">LIVE DATA</span></div>
</div>
""", unsafe_allow_html=True)

# ==================== 6. EXECUTIVE SUMMARY (KPI CARDS) ====================
st.markdown('<div class="section-title">Executive Summary</div>', unsafe_allow_html=True)

total_rev = tx_df['total_value'].sum() if not tx_df.empty else 0
total_tx = len(tx_df) if not tx_df.empty else 0
total_prod = tx_df['nama_barang'].nunique() if not tx_df.empty else 0
avg_tx = total_rev / total_tx if total_tx > 0 else 0

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown(f'<div class="kpi-card"><div class="kpi-label">Total Revenue</div><div class="kpi-value">{format_currency(total_rev)}</div><div class="kpi-sub positive">↑ Aktif</div></div>', unsafe_allow_html=True)
with col2:
    st.markdown(f'<div class="kpi-card"><div class="kpi-label">Total Transaksi</div><div class="kpi-value">{total_tx:,}</div><div class="kpi-sub">Transaksi sukses</div></div>', unsafe_allow_html=True)
with col3:
    st.markdown(f'<div class="kpi-card"><div class="kpi-label">Produk Unik</div><div class="kpi-value">{total_prod:,}</div><div class="kpi-sub">SKU terdaftar</div></div>', unsafe_allow_html=True)
with col4:
    st.markdown(f'<div class="kpi-card"><div class="kpi-label">Rata-rata / Transaksi</div><div class="kpi-value">{format_currency(avg_tx)}</div><div class="kpi-sub">Basket size</div></div>', unsafe_allow_html=True)

# ==================== 7. TIME SERIES & FORECAST ====================
st.markdown('<div class="section-title">Revenue Trend & Forecast</div>', unsafe_allow_html=True)

col_chart, col_insight = st.columns([7, 3])

with col_chart:
    hist_df = data['sales_history']
    fc_df = data['sales_forecast']
    
    fig = go.Figure()
    
    if not hist_df.empty and 'revenue' in hist_df.columns:
        date_col = 'date' if 'date' in hist_df.columns else hist_df.columns[0]
        fig.add_trace(go.Scatter(
            x=pd.to_datetime(hist_df[date_col]), y=hist_df['revenue'],
            name='Aktual', mode='lines', line=dict(color='#0F172A', width=2),
            fill='tozeroy', fillcolor='rgba(15, 23, 42, 0.05)'
        ))
    
    if not fc_df.empty and 'forecast_revenue' in fc_df.columns:
        date_col = 'date' if 'date' in fc_df.columns else fc_df.columns[0]
        fig.add_trace(go.Scatter(
            x=pd.to_datetime(fc_df[date_col]), y=fc_df['forecast_revenue'],
            name='Forecast', mode='lines+markers', line=dict(color='#E30613', width=2, dash='dot')
        ))
        
    fig.update_layout(
        margin=dict(l=0, r=0, t=10, b=0), height=380,
        plot_bgcolor='white', paper_bgcolor='white', hovermode='x unified',
        legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1)
    )
    fig.update_xaxes(showgrid=False, linecolor='#E2E8F0')
    fig.update_yaxes(showgrid=True, gridcolor='#F1F5F9', linecolor='#E2E8F0')
    
    st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False, 'scrollZoom': True})

with col_insight:
    st.markdown("""
    <div class="kpi-card" style="height: 380px; background: #F8FAFC;">
        <div class="kpi-label" style="color: #E30613;">💡 Insight</div>
        <p style="font-size: 14px; color: #334155; line-height: 1.6;">
            Grafik di samping menunjukkan pergerakan pendapatan historis dan proyeksi ke depan. 
            <br><br>
            <b>Action:</b> Gunakan <i>scroll</i> pada grafik untuk melakukan <i>zoom-in</i> pada periode tertentu.
        </p>
    </div>
    """, unsafe_allow_html=True)

# ==================== 8. PRODUCT PORTFOLIO (TABS) ====================
st.markdown('<div class="section-title">Product Portfolio</div>', unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(["🔥 Class A (Top)", "⚡ Class B (Mid)", "🌱 Class C (Low)"])

def render_portfolio_tab(df, title, color):
    if df.empty: 
        st.info(f"Data {title} tidak tersedia.")
        return
    
    col_bar, col_pie = st.columns(2)
    with col_bar:
        top_10 = df.head(10)
        fig_bar = px.bar(top_10, x='total_value', y='nama_barang', orientation='h',
                         labels={'total_value': 'Revenue', 'nama_barang': ''},
                         color_discrete_sequence=[color])
        fig_bar.update_layout(margin=dict(l=0, r=0, t=0, b=0), height=300, plot_bgcolor='white')
        fig_bar.update_yaxes(categoryorder='total ascending')
        st.plotly_chart(fig_bar, use_container_width=True, config={'displayModeBar': False})
        
    with col_pie:
        fig_pie = px.pie(df.head(5), values='total_value', names='nama_barang', hole=0.6,
                         color_discrete_sequence=px.colors.sequential.Reds_r)
        fig_pie.update_layout(margin=dict(l=0, r=0, t=0, b=0), height=300, showlegend=False)
        fig_pie.update_traces(textposition='inside', textinfo='percent')
        st.plotly_chart(fig_pie, use_container_width=True, config={'displayModeBar': False})

with tab1: render_portfolio_tab(data['top_products'], "Class A", "#E30613")
with tab2: render_portfolio_tab(data['mid_products'], "Class B", "#F59E0B")
with tab3: render_portfolio_tab(data['low_products'], "Class C", "#10B981")

# ==================== 9. BUSINESS INTELLIGENCE (BUNDLING & CROSS-SELL) ====================
st.markdown('<div class="section-title">Business Intelligence & Recommendations</div>', unsafe_allow_html=True)

bi_tab1, bi_tab2 = st.tabs(["📦 Bundling Strategies", "🔄 Cross-Selling Opportunities"])

def render_bi_cards(df, title):
    if df.empty:
        st.info(f"Data {title} tidak tersedia.")
        return
        
    # Urutkan berdasarkan business_score tertinggi
    top_items = df.sort_values('business_score', ascending=False).head(5)
    
    for idx, row in top_items.iterrows():
        ant = str(row['antecedents'])[:80] + "..." if len(str(row['antecedents'])) > 80 else row['antecedents']
        con = str(row['consequents'])[:80] + "..." if len(str(row['consequents'])) > 80 else row['consequents']
        lift = row['lift']
        score = row['business_score']
        
        st.markdown(f"""
        <div style="background: white; border: 1px solid #E2E8F0; border-radius: 8px; padding: 16px; margin-bottom: 12px; display: flex; justify-content: space-between; align-items: center;">
            <div style="flex: 1;">
                <span style="font-size: 12px; color: #64748B; font-weight: 600;">Beli:</span>
                <div style="font-size: 14px; font-weight: 500; color: #0F172A; margin-top: 4px;">{ant}</div>
            </div>
            <div style="padding: 0 20px; color: #E30613; font-weight: bold;">➔</div>
            <div style="flex: 1;">
                <span style="font-size: 12px; color: #64748B; font-weight: 600;">Rekomendasi:</span>
                <div style="font-size: 14px; font-weight: 500; color: #0F172A; margin-top: 4px;">{con}</div>
            </div>
            <div style="text-align: right; min-width: 120px;">
                <span style="background: #FEF2F2; color: #E30613; padding: 4px 8px; border-radius: 4px; font-size: 12px; font-weight: 700;">{score:.2f} Score</span>
                <br>
                <span style="font-size: 11px; color: #64748B;">{lift:.1f}x Lift</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

with bi_tab1:
    render_bi_cards(data['bundles'], "Bundling")
    
with bi_tab2:
    render_bi_cards(data['cross_sell'], "Cross-Selling")