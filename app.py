import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import os
import warnings
warnings.filterwarnings('ignore')

# ==================== 1. KONFIGURASI HALAMAN ====================
st.set_page_config(page_title="EraPhone Cockpit", layout="wide", initial_sidebar_state="expanded")

# ==================== 2. CSS PAKSA PUTIH TOTAL (TANPA TRIK) ====================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    
    /* Paksa Terang Total */
    html, body, [class*="css"], .stApp { 
        font-family: 'Inter', sans-serif !important; 
        background-color: #F8FAFC !important; 
    }
    h1, h2, h3, h4, h5, h6, p, span, label, div { color: #0F172A !important; }
    
    .block-container { padding-top: 2rem !important; padding-bottom: 3rem !important; max-width: 1450px; }
    #MainMenu, footer, header { visibility: hidden; }

    /* KPI Grid */
    .kpi-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin-bottom: 24px; }
    .kpi-card { background: #FFFFFF !important; border-radius: 12px; padding: 20px; border: 1px solid #E2E8F0; border-left: 4px solid #E30613; box-shadow: 0 1px 3px rgba(0,0,0,0.04); }
    .kpi-title { font-size: 12px; font-weight: 600; color: #64748B !important; text-transform: uppercase; margin-bottom: 8px; }
    .kpi-value { font-size: 28px; font-weight: 800; color: #0F172A !important; margin: 0; line-height: 1.2; }
    .kpi-desc { font-size: 13px; font-weight: 500; color: #10B981 !important; margin-top: 8px; }

    /* Section Titles */
    .section-title { font-size: 20px; font-weight: 700; color: #0F172A !important; margin: 2rem 0 1rem 0; padding-bottom: 10px; border-bottom: 2px solid #E2E8F0; display: flex; align-items: center; gap: 8px; }
    .section-title::before { content: ''; display: inline-block; width: 4px; height: 20px; background: #E30613; border-radius: 2px; }

    /* Custom Warning Box (Pengganti st.warning) */
    .custom-warning {
        background-color: #FEF3C7; color: #92400E; padding: 16px; border-radius: 8px; 
        border: 1px solid #FDE68A; font-weight: 500; margin-bottom: 16px;
    }
    .custom-info {
        background-color: #E0F2FE; color: #075985; padding: 16px; border-radius: 8px; 
        border: 1px solid #BAE6FD; font-weight: 500; margin-bottom: 16px;
    }
</style>
""", unsafe_allow_html=True)

# ==================== 3. LOAD DATA (AUTO DETECT FILE) ====================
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
            
    # AUTO DETECT PRIORITY ACTION FILE
    priority_file = None
    for f in os.listdir('.'):
        if 'priority' in f.lower() and f.endswith('.csv'):
            priority_file = f
            break
            
    if priority_file:
        try: data['priority'] = pd.read_csv(priority_file)
        except: data['priority'] = pd.DataFrame()
    else:
        data['priority'] = pd.DataFrame()
        
    return data

data = load_all_data()
tx_df = data['tx']

# ==================== 4. SIDEBAR (SIMULATOR) ====================
with st.sidebar:
    st.markdown("### ⚙️ Parameter Simulasi")
    growth = st.slider("Target Pertumbuhan (%)", -20, 50, 5)
    basket = st.slider("Kenaikan Belanja (%)", 0, 30, 10)
    price = st.slider("Penyesuaian Harga (%)", -10, 20, 0)
    
    multiplier = (1 + (growth/100)) * (1 + (basket/100)) * (1 + (price/100))
    st.metric("Faktor Pengali", f"{multiplier:.2f}x")

# ==================== 5. HEADER & KPI ====================
st.markdown("<h1 style='font-size: 32px; font-weight: 800; margin: 0;'>EraPhone Intelligence</h1>", unsafe_allow_html=True)
st.markdown("<p style='color: #64748B; margin-bottom: 2rem;'>Executive Cockpit & Decision Support</p>", unsafe_allow_html=True)

try:
    if not tx_df.empty and 'total_value' in tx_df.columns:
        total_rev = tx_df['total_value'].sum()
        total_tx = len(tx_df)
        total_prod = tx_df['nama_barang'].nunique() if 'nama_barang' in tx_df.columns else 0
        avg_basket = total_rev / total_tx if total_tx > 0 else 0
        total_brands = tx_df['brand'].nunique() if 'brand' in tx_df.columns else 0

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
    else:
        st.markdown("<div class='custom-warning'>File `df_analysis.csv` tidak ditemukan atau format tidak sesuai.</div>", unsafe_allow_html=True)
except Exception as e:
    st.markdown(f"<div class='custom-warning'>Error memuat KPI: {e}</div>", unsafe_allow_html=True)

# ==================== 6. TIME SERIES ====================
st.markdown('<div class="section-title">Proyeksi Pendapatan & Simulasi</div>', unsafe_allow_html=True)

try:
    hist_df = data['hist']
    fc_df = data['fc']
    
    if not fc_df.empty and 'forecast_revenue' in fc_df.columns:
        fc_date = 'tanggal' if 'tanggal' in fc_df.columns else fc_df.columns[0]
        fc_df['simulated'] = fc_df['forecast_revenue'] * multiplier
        
        fig_sim = go.Figure()
        
        if not hist_df.empty:
            hist_date = 'tanggal_order' if 'tanggal_order' in hist_df.columns else hist_df.columns[0]
            fig_sim.add_trace(go.Scatter(x=pd.to_datetime(hist_df[hist_date]), y=hist_df['revenue'], name='Historis', mode='lines', line=dict(color='#1E293B', width=2.5)))
        
        if 'lower_ci' in fc_df.columns and 'upper_ci' in fc_df.columns:
            fig_sim.add_trace(go.Scatter(
                x=pd.concat([pd.to_datetime(fc_df[fc_date]), pd.to_datetime(fc_df[fc_date])[::-1]]),
                y=pd.concat([fc_df['upper_ci'] * multiplier, (fc_df['lower_ci'] * multiplier)[::-1]]),
                fill='toself', fillcolor='rgba(148, 163, 184, 0.2)', line=dict(color='rgba(255,255,255,0)'), name='Batas Keyakinan', hoverinfo='skip'
            ))
        
        fig_sim.add_trace(go.Scatter(x=pd.to_datetime(fc_df[fc_date]), y=fc_df['forecast_revenue'], name='Prediksi Awal', mode='lines', line=dict(color='#94A3B8', width=2, dash='dot')))
        fig_sim.add_trace(go.Scatter(x=pd.to_datetime(fc_df[fc_date]), y=fc_df['simulated'], name='Simulasi', mode='lines+markers', line=dict(color='#E30613', width=3), marker=dict(size=8)))
        
        # GUNAKAN TEMPLATE PLOTLY_WHITE MURNI
        fig_sim.update_layout(
            template="plotly_white", 
            height=350, margin=dict(l=0, r=0, t=10, b=0), 
            legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1, font=dict(color='#0F172A'))
        )
        st.plotly_chart(fig_sim, use_container_width=True, config={'displayModeBar': False})
    else:
        st.markdown("<div class='custom-info'>Data Forecast tidak ditemukan. Grafik tidak dapat ditampilkan.</div>", unsafe_allow_html=True)
except Exception as e:
    st.markdown(f"<div class='custom-warning'>Gagal memuat Simulasi: {e}</div>", unsafe_allow_html=True)

# ==================== 7. PRODUCT PORTFOLIO ====================
st.markdown('<div class="section-title">Portofolio Produk (Pareto ABC)</div>', unsafe_allow_html=True)

tab_a, tab_b, tab_c = st.tabs(["Kelas A", "Kelas B", "Kelas C"])

def render_abc(df, color):
    if df.empty: return st.markdown("<div class='custom-info'>Data tidak tersedia.</div>", unsafe_allow_html=True)
    try:
        c1, c2 = st.columns([2, 1])
        with c1:
            x_col = 'total_value' if 'total_value' in df.columns else df.columns[1]
            y_col = 'nama_barang' if 'nama_barang' in df.columns else df.columns[0]
            fig = px.bar(df.head(10), x=x_col, y=y_col, orientation='h', color_discrete_sequence=[color], text=x_col)
            fig.update_traces(texttemplate='Rp %{text:,.0f}', textposition='outside', textfont=dict(color='#0F172A'))
            fig.update_layout(template="plotly_white", height=350, margin=dict(l=0, r=0, t=0, b=0), yaxis=dict(categoryorder='total ascending', title=''), xaxis=dict(title=''))
            st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})
        with c2:
            fig_pie = px.pie(df.head(5), values=x_col, names=y_col, hole=0.6, color_discrete_sequence=px.colors.sequential.Reds_r)
            fig_pie.update_layout(template="plotly_white", height=350, margin=dict(l=0, r=0, t=0, b=0), showlegend=False)
            fig_pie.update_traces(textposition='inside', textinfo='percent', textfont=dict(color='white'))
            st.plotly_chart(fig_pie, use_container_width=True, config={'displayModeBar': False})
    except Exception as e:
        st.markdown(f"<div class='custom-warning'>Struktur data CSV tidak dikenali. (Error: {e})</div>", unsafe_allow_html=True)

with tab_a: render_abc(data['top_prod'], "#E30613")
with tab_b: render_abc(data['mid_prod'], "#F59E0B")
with tab_c: render_abc(data['low_prod'], "#10B981")

# ==================== 8. ACTION CENTER ====================
st.markdown('<div class="section-title">Pusat Aksi & Prioritas</div>', unsafe_allow_html=True)

try:
    priority_df = data['priority']
    if not priority_df.empty:
        cols = st.columns(3)
        for idx, (_, row) in enumerate(priority_df.head(3).iterrows()):
            title_text = str(row.iloc[0])[:60] + "..."
            desc_text = str(row.iloc[1])[:100] + "..." if len(row) > 1 else ""
            
            with cols[idx % 3]:
                st.markdown(f"""
                <div style="background: white; border-radius: 12px; padding: 20px; border-top: 4px solid #E30613; box-shadow: 0 4px 6px rgba(0,0,0,0.05); height: 100%;">
                    <div style="font-size: 11px; font-weight: 800; color: #E30613; text-transform: uppercase; margin-bottom: 8px;">Rekomendasi Aksi</div>
                    <div style="font-size: 14px; font-weight: 600; color: #0F172A; margin-bottom: 8px;">{title_text}</div>
                    <div style="font-size: 13px; color: #64748B;">{desc_text}</div>
                </div>
                """, unsafe_allow_html=True)
    else:
        st.markdown("<div class='custom-warning'>File Priority Action tidak ditemukan. Pastikan file CSV berekstensi .csv dan mengandung kata 'priority' di namanya.</div>", unsafe_allow_html=True)
except Exception as e:
    st.markdown(f"<div class='custom-warning'>Gagal memuat Pusat Aksi: {e}</div>", unsafe_allow_html=True)

# ==================== 9. BUNDLING & CROSS-SELL ====================
st.markdown('<div class="section-title">Peluang Penjualan Tambahan</div>', unsafe_allow_html=True)

bi_tab1, bi_tab2 = st.tabs(["Bundling", "Cross-Selling"])

def render_recs(df):
    if df.empty: return st.markdown("<div class='custom-info'>Data tidak tersedia.</div>", unsafe_allow_html=True)
    try:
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
                        <div style="font-size: 13px; font-weight: 700; color: #0F172A;">Beli: {ant}...</div>
                        <div style="background: #FEF2F2; color: #E30613; padding: 2px 6px; border-radius: 4px; font-size: 11px; font-weight: 700;">{lift:.1f}x</div>
                    </div>
                    <div style="font-size: 13px; font-weight: 600; color: #10B981; margin-top: 8px;">➔ Tawarkan: {con}...</div>
                </div>
                """, unsafe_allow_html=True)
    except Exception as e:
        st.markdown(f"<div class='custom-warning'>Struktur data tidak dikenali: {e}</div>", unsafe_allow_html=True)

with bi_tab1: render_recs(data['bundles'])
with bi_tab2: render_recs(data['cross_sell'])