import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import os

# ==================== 1. KONFIGURASI ====================
st.set_page_config(page_title="EraPhone Executive", layout="wide", initial_sidebar_state="collapsed")

# Suntikan Tema Bawaan (Light Mode)
st._config.set_option(f"theme.base", "light")
st._config.set_option(f"theme.primaryColor", "#E30613")
st._config.set_option(f"theme.backgroundColor", "#F8FAFC") # Latar belakang sangat terang
st._config.set_option(f"theme.secondaryBackgroundColor", "#FFFFFF")
st._config.set_option(f"theme.textColor", "#0F172A")

# ==================== 2. CSS UI/UX PREMIUM ====================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    
    /* Sembunyikan toolbar */
    header { visibility: hidden !important; }
    #MainMenu { visibility: hidden !important; }
    footer { visibility: hidden !important; }
    [data-testid="stToolbar"] { display: none !important; }
    
    /* Layout Global */
    html, body, [class*="css"], .stApp { font-family: 'Inter', sans-serif !important; }
    .block-container { padding-top: 3rem !important; max-width: 1400px; }
    
    /* KPI Grid Modern */
    .kpi-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 20px; margin-bottom: 30px; }
    .kpi-card { 
        background: #FFFFFF; 
        border-radius: 16px; 
        padding: 24px; 
        border: 1px solid rgba(226, 232, 240, 0.6);
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.02), 0 2px 4px -1px rgba(0, 0, 0, 0.02);
        transition: all 0.3s ease;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }
    .kpi-card:hover { 
        transform: translateY(-4px); 
        box-shadow: 0 12px 20px -3px rgba(0, 0, 0, 0.05);
        border-color: #E2E8F0;
    }
    .kpi-title { font-size: 13px; font-weight: 600; color: #64748B; text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 12px; }
    .kpi-value { font-size: 28px; font-weight: 800; color: #0F172A; margin-bottom: 8px; line-height: 1.2; }
    .kpi-desc { font-size: 13px; font-weight: 500; color: #10B981; }
    
    /* Panel Parameter */
    .param-panel {
        background: #FFFFFF; border-radius: 16px; padding: 24px;
        border: 1px solid rgba(226, 232, 240, 0.6);
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.02);
        height: 100%;
    }
    .param-title { font-size: 16px; font-weight: 700; color: #0F172A; margin-bottom: 20px; display: flex; align-items: center; gap: 8px; }

    /* Judul Seksi */
    .section-title { font-size: 22px; font-weight: 800; color: #0F172A; margin: 2.5rem 0 1.5rem 0; letter-spacing: -0.5px; }
    
    /* Tab Modern */
    .stTabs [data-baseweb="tab-list"] { gap: 8px; border-bottom: none; }
    .stTabs [data-baseweb="tab"] { 
        background-color: transparent; border: none; padding: 8px 16px; 
        font-weight: 600; color: #64748B; border-radius: 8px;
    }
    .stTabs [aria-selected="true"] { background-color: #FEE2E2 !important; color: #E30613 !important; }
</style>
""", unsafe_allow_html=True)

# ==================== 3. LOAD DATA ====================
@st.cache_data
def load_all_data():
    files = {
        'tx': 'df_analysis.csv', 'top_prod': 'produk_kelas_A.csv',
        'mid_prod': 'produk_kelas_B.csv', 'low_prod': 'produk_kelas_C.csv',
        'bundles': 'decision_bundling.csv', 'cross_sell': 'decision_cross_selling.csv',
        'hist': 'time_series_revenue_actual.csv', 'fc': 'time_series_revenue_forecast.csv'
    }
    data = {}
    for k, f in files.items():
        try: 
            if os.path.exists(f): data[k] = pd.read_csv(f)
            else: data[k] = pd.DataFrame()
        except: data[k] = pd.DataFrame()
    return data

data = load_all_data()
tx_df = data['tx']

# ==================== 4. HEADER & KPI ====================
st.markdown("<h1 style='font-size: 34px; font-weight: 800; margin: 0; letter-spacing: -1px; color: #0F172A;'>EraPhone Intelligence</h1>", unsafe_allow_html=True)
st.markdown("<p style='color: #64748B; font-size: 16px; margin-bottom: 2rem;'>Executive Cockpit & Decision Support</p>", unsafe_allow_html=True)

if not tx_df.empty and 'total_value' in tx_df.columns:
    total_rev = tx_df['total_value'].sum()
    total_tx = len(tx_df)
    total_prod = tx_df['nama_barang'].nunique() if 'nama_barang' in tx_df.columns else 0
    avg_basket = total_rev / total_tx if total_tx > 0 else 0
    total_brands = tx_df['brand'].nunique() if 'brand' in tx_df.columns else 0

    # Format string agar tidak terpotong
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
            <div class="kpi-desc" style="color:#64748B;">Struk berhasil</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">Rata-rata Belanja</div>
            <div class="kpi-value">{basket_str}</div>
            <div class="kpi-desc" style="color:#64748B;">Per transaksi</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">Produk & Merek</div>
            <div class="kpi-value">{total_prod} / {total_brands}</div>
            <div class="kpi-desc" style="color:#64748B;">SKU / Brand</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# ==================== 5. GRAFIK & PARAMETER ====================
st.markdown('<div class="section-title">Proyeksi Pendapatan & Simulasi</div>', unsafe_allow_html=True)

col_param, col_chart = st.columns([1, 3], gap="large")

with col_param:
    # Kotak pembungkus parameter
    st.markdown("""
    <div class="param-panel">
        <div class="param-title">⚙️ Parameter Simulasi</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Slider diletakkan di atas kotak (menggunakan trik margin negatif untuk visual)
    st.markdown("<div style='margin-top: -80px; padding: 0 20px;'>", unsafe_allow_html=True)
    growth = st.slider("Target Pertumbuhan (%)", -20, 50, 5)
    basket = st.slider("Kenaikan Belanja (%)", 0, 30, 10)
    price = st.slider("Penyesuaian Harga (%)", -10, 20, 0)
    
    multiplier = (1 + (growth/100)) * (1 + (basket/100)) * (1 + (price/100))
    
    st.markdown("<hr style='margin: 20px 0; border-color: #E2E8F0;'>", unsafe_allow_html=True)
    st.metric("Total Dampak Strategi", f"+{(multiplier-1)*100:.1f}%", f"{multiplier:.2f}x Lipat")
    st.markdown("</div>", unsafe_allow_html=True)

with col_chart:
    hist_df = data['hist']
    fc_df = data['fc']
    
    if not fc_df.empty and 'forecast_revenue' in fc_df.columns:
        fc_date = 'tanggal' if 'tanggal' in fc_df.columns else fc_df.columns[0]
        fc_df[fc_date] = pd.to_datetime(fc_df[fc_date]).dt.date
        fc_df['simulated'] = fc_df['forecast_revenue'] * multiplier
        
        fig_sim = go.Figure()
        
        # 1. Historis (Gradient Area)
        if not hist_df.empty:
            hist_date = 'tanggal_order' if 'tanggal_order' in hist_df.columns else hist_df.columns[0]
            hist_df[hist_date] = pd.to_datetime(hist_df[hist_date]).dt.date
            
            fig_sim.add_trace(go.Scatter(
                x=hist_df[hist_date], y=hist_df['revenue'], name='Historis', 
                mode='lines', line=dict(color='#1E293B', width=3),
                fill='tozeroy', fillcolor='rgba(30, 41, 59, 0.04)', 
                hovertemplate='<b>%{x|%d %B %Y}</b><br>Pendapatan: Rp %{y:,.0f}<extra></extra>'
            ))
        
        # 2. Batas Keyakinan
        if 'lower_ci' in fc_df.columns and 'upper_ci' in fc_df.columns:
            fig_sim.add_trace(go.Scatter(
                x=pd.concat([pd.Series(fc_df[fc_date]), pd.Series(fc_df[fc_date])[::-1]]),
                y=pd.concat([fc_df['upper_ci'] * multiplier, (fc_df['lower_ci'] * multiplier)[::-1]]),
                fill='toself', fillcolor='rgba(227, 6, 19, 0.08)', line=dict(color='rgba(255,255,255,0)'), 
                name='Batas Keyakinan', hoverinfo='skip'
            ))
        
        # 3. Prediksi Awal
        fig_sim.add_trace(go.Scatter(
            x=fc_df[fc_date], y=fc_df['forecast_revenue'], name='Prediksi Awal', 
            mode='lines', line=dict(color='#94A3B8', width=2, dash='dot'),
            hovertemplate='<b>%{x|%d %B %Y}</b><br>Prediksi: Rp %{y:,.0f}<extra></extra>'
        ))
        
        # 4. Simulasi
        fig_sim.add_trace(go.Scatter(
            x=fc_df[fc_date], y=fc_df['simulated'], name='Simulasi', 
            mode='lines+markers', line=dict(color='#E30613', width=3), marker=dict(size=8, symbol='circle'),
            hovertemplate='<b>%{x|%d %B %Y}</b><br>Simulasi: Rp %{y:,.0f}<extra></extra>'
        ))
        
        # Layout Grafik Modern
        fig_sim.update_layout(
            template="plotly_white", height=400,
            margin=dict(l=0, r=0, t=10, b=0),
            plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
            legend=dict(orientation='h', yanchor='bottom', y=1.05, xanchor='right', x=1, title=None),
            hovermode="x unified",
            xaxis=dict(showgrid=False, tickformat="%d %b", hoverformat="%d %B %Y"),
            yaxis=dict(showgrid=True, gridcolor='#F1F5F9')
        )
        st.plotly_chart(fig_sim, use_container_width=True, config={'displayModeBar': False})
    else:
        st.info("Data Forecast tidak ditemukan.")

# ==================== 6. PRODUCT PORTFOLIO ====================
st.markdown('<div class="section-title">Portofolio Produk (Pareto ABC)</div>', unsafe_allow_html=True)

tab_a, tab_b, tab_c = st.tabs(["Kelas A (Terlaris)", "Kelas B (Menengah)", "Kelas C (Lambat)"])

def render_abc(df, color):
    if df.empty: return st.info("Data tidak tersedia.")
    c1, c2 = st.columns([2, 1], gap="large")
    with c1:
        x_col = 'total_value' if 'total_value' in df.columns else df.columns[1]
        y_col = 'nama_barang' if 'nama_barang' in df.columns else df.columns[0]
        fig = px.bar(df.head(10), x=x_col, y=y_col, orientation='h', color_discrete_sequence=[color], text=x_col)
        fig.update_traces(texttemplate='Rp %{text:,.0f}', textposition='outside', marker_line_width=0)
        fig.update_layout(
            template="plotly_white", height=350, margin=dict(l=0, r=0, t=0, b=0), 
            yaxis=dict(categoryorder='total ascending', title=''), xaxis=dict(title=''),
            plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)'
        )
        st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})
    with c2:
        fig_pie = px.pie(df.head(5), values=x_col, names=y_col, hole=0.6, color_discrete_sequence=px.colors.sequential.Reds_r)
        fig_pie.update_layout(
            template="plotly_white", height=350, margin=dict(l=0, r=0, t=0, b=0), showlegend=False,
            plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)'
        )
        fig_pie.update_traces(textposition='inside', textinfo='percent', textfont=dict(color='white'))
        st.plotly_chart(fig_pie, use_container_width=True, config={'displayModeBar': False})

with tab_a: render_abc(data['top_prod'], "#E30613")
with tab_b: render_abc(data['mid_prod'], "#F59E0B")
with tab_c: render_abc(data['low_prod'], "#10B981")

# ==================== 7. BUNDLING & CROSS-SELL ====================
st.markdown('<div class="section-title">Peluang Penjualan Tambahan</div>', unsafe_allow_html=True)

bi_tab1, bi_tab2 = st.tabs(["Paket Bundling", "Cross-Selling"])

def render_recs(df):
    if df.empty: return st.info("Data tidak tersedia.")
    top = df.head(4)
    cols = st.columns(2, gap="medium")
    for idx, (_, row) in enumerate(top.iterrows()):
        ant = str(row.get('antecedents', ''))[:35]
        con = str(row.get('consequents', ''))[:35]
        lift = row.get('lift', 0)
        
        with cols[idx % 2]:
            st.markdown(f"""
            <div style="background: #FFFFFF; border-radius: 12px; padding: 20px; margin-bottom: 16px; box-shadow: 0 4px 15px rgba(0,0,0,0.03); border: 1px solid #F1F5F9;">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
                    <span style="background: #F0FDF4; color: #16A34A; padding: 4px 10px; border-radius: 20px; font-size: 12px; font-weight: 700;">Potensi {lift:.1f}x</span>
                    <span style="color: #94A3B8; font-size: 12px;">Rekomendasi</span>
                </div>
                <div style="font-size: 14px; font-weight: 600; color: #1E293B; margin-bottom: 8px; line-height: 1.4;">
                    <span style="color: #64748B; font-weight: 400;">Jika beli:</span> {ant}...
                </div>
                <div style="font-size: 14px; font-weight: 700; color: #E30613; background: #FEF2F2; padding: 12px; border-radius: 8px;">
                    ➔ Tawarkan: {con}...
                </div>
            </div>
            """, unsafe_allow_html=True)

with bi_tab1: render_recs(data['bundles'])
with bi_tab2: render_recs(data['cross_sell'])