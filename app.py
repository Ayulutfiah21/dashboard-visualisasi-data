import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import warnings
warnings.filterwarnings('ignore')

# ==================== 1. KONFIGURASI HALAMAN ====================
st.set_page_config(page_title="EraPhone Intelligence | Executive", layout="wide", initial_sidebar_state="expanded")

# ==================== 2. CUSTOM CSS: PREMIUM & MODERN UI ====================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
    
    .stApp { background-color: #F4F7F9; }
    .block-container { padding-top: 2rem !important; padding-bottom: 3rem !important; max-width: 1500px; }
    #MainMenu, footer, header { visibility: hidden; }
    
    /* KPI Cards */
    .kpi-container {
        background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 16px;
        padding: 24px; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative; overflow: hidden;
    }
    .kpi-container::before {
        content: ''; position: absolute; top: 0; left: 0; width: 4px; height: 100%; background: #E30613;
    }
    .kpi-container:hover { transform: translateY(-4px); box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1); border-color: #CBD5E1; }
    .kpi-label { font-size: 13px; font-weight: 600; color: #64748B; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 8px; }
    .kpi-value { font-size: 32px; font-weight: 800; color: #0F172A; margin: 0; letter-spacing: -0.03em; }
    .kpi-sub { font-size: 13px; font-weight: 500; color: #10B981; margin-top: 8px; display: flex; align-items: center; gap: 4px; }
    
    /* Section Headers */
    .section-header {
        font-size: 20px; font-weight: 800; color: #0F172A;
        margin: 3rem 0 1.5rem 0; padding-bottom: 12px;
        border-bottom: 2px solid #E2E8F0; display: flex; align-items: center; gap: 10px;
    }
    .section-header::before { content: ''; display: inline-block; width: 6px; height: 24px; background: #E30613; border-radius: 4px; }

    /* Simulator Panel */
    .sim-panel {
        background: linear-gradient(145deg, #ffffff 0%, #f8fafc 100%);
        border: 1px solid #E2E8F0; border-radius: 16px; padding: 24px; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.02);
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] { gap: 8px; background-color: transparent; border-bottom: 1px solid #E2E8F0; padding-bottom: 8px; }
    .stTabs [data-baseweb="tab"] { background-color: transparent; border: none; border-radius: 8px; padding: 10px 20px; color: #64748B; font-weight: 600; transition: all 0.2s; }
    .stTabs [data-baseweb="tab"]:hover { background-color: #F1F5F9; color: #0F172A; }
    .stTabs [aria-selected="true"] { background-color: #E30613 !important; color: white !important; box-shadow: 0 4px 6px -1px rgba(227, 6, 19, 0.2); }

    /* Recommendation Cards */
    .rec-card {
        background: white; border-radius: 12px; padding: 20px; margin-bottom: 16px;
        border: 1px solid #E2E8F0; border-left: 6px solid #E30613;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05); transition: all 0.2s;
    }
    .rec-card:hover { border-color: #CBD5E1; box-shadow: 0 4px 6px rgba(0,0,0,0.05); }
    .rec-badge { display: inline-block; padding: 4px 10px; border-radius: 6px; font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; background: #FEF2F2; color: #E30613; margin-bottom: 8px; }
    .rec-title { font-size: 15px; font-weight: 700; color: #0F172A; margin-bottom: 6px; }
    .rec-desc { font-size: 13px; color: #475569; line-height: 1.5; }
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
    st.markdown("### 🎯 Global Filters")
    st.markdown("---")
    if not tx_df.empty and 'brand' in tx_df.columns:
        brands = ["Semua Brand"] + sorted(tx_df['brand'].dropna().unique().tolist())
        selected_brand = st.multiselect("Pilih Brand", brands, default=["Semua Brand"])
        if "Semua Brand" not in selected_brand and selected_brand:
            tx_df = tx_df[tx_df['brand'].isin(selected_brand)]
    st.markdown("---")
    st.caption("EraPhone Intelligence Suite")

# ==================== 5. HEADER ====================
st.markdown("""
<div style="display: flex; justify-content: space-between; align-items: flex-end; border-bottom: 1px solid #E2E8F0; padding-bottom: 1.5rem; margin-bottom: 2rem;">
    <div>
        <h1 style="font-size: 36px; font-weight: 800; color: #0F172A; margin: 0; letter-spacing: -0.03em;">EraPhone Intelligence</h1>
        <p style="font-size: 15px; color: #64748B; margin: 4px 0 0 0; font-weight: 500;">Advanced Business Intelligence & Decision Support System</p>
    </div>
    <div style="background: #E30613; color: white; padding: 8px 16px; border-radius: 8px; font-size: 13px; font-weight: 700; letter-spacing: 0.05em;">LIVE DATA</div>
</div>
""", unsafe_allow_html=True)

# ==================== 6. KPI CARDS ====================
total_rev = tx_df['total_value'].sum() if not tx_df.empty else 0
total_tx = len(tx_df) if not tx_df.empty else 0
avg_tx = total_rev / total_tx if total_tx > 0 else 0
top_brand = tx_df.groupby('brand')['total_value'].sum().idxmax() if not tx_df.empty else "N/A"

col1, col2, col3, col4 = st.columns(4)
with col1: st.markdown(f'<div class="kpi-container"><div class="kpi-label">Total Revenue</div><div class="kpi-value">Rp {total_rev/1_000_000:,.1f} Jt</div><div class="kpi-sub">↑ Aktif</div></div>', unsafe_allow_html=True)
with col2: st.markdown(f'<div class="kpi-container"><div class="kpi-label">Total Transaksi</div><div class="kpi-value">{total_tx:,}</div><div class="kpi-sub">Transaksi Sukses</div></div>', unsafe_allow_html=True)
with col3: st.markdown(f'<div class="kpi-container"><div class="kpi-label">Rata-rata / Transaksi</div><div class="kpi-value">Rp {avg_tx/1_000:,.0f} K</div><div class="kpi-sub">Basket Size</div></div>', unsafe_allow_html=True)
with col4: st.markdown(f'<div class="kpi-container"><div class="kpi-label">Top Brand</div><div class="kpi-value">{top_brand}</div><div class="kpi-sub">Berdasarkan Revenue</div></div>', unsafe_allow_html=True)

# ==================== 7. SCENARIO SIMULATOR (FIXED) ====================
st.markdown('<div class="section-header">Scenario Simulator (What-If Analysis)</div>', unsafe_allow_html=True)

col_sim1, col_sim2 = st.columns([1, 3])

with col_sim1:
    st.markdown('<div class="sim-panel">', unsafe_allow_html=True)
    st.markdown("#### ⚙️ Parameter")
    growth_rate = st.slider("Asumsi Growth (%)", -20, 50, 5)
    cross_sell_impact = st.slider("Kenaikan Basket Size (%)", 0, 30, 10)
    price_adj = st.slider("Penyesuaian Harga (%)", -10, 20, 0)
    
    multiplier = (1 + (growth_rate/100)) * (1 + (cross_sell_impact/100)) * (1 + (price_adj/100))
    
    st.markdown("---")
    st.metric("Simulation Multiplier", f"{multiplier:.2f}x", delta=f"{multiplier-1:+.2%}")
    st.markdown('</div>', unsafe_allow_html=True)

with col_sim2:
    hist_df = data['hist']
    fc_df = data['fc']
    
    if not fc_df.empty and 'forecast_revenue' in fc_df.columns:
        # Kalkulasi Simulasi
        fc_df['simulated_revenue'] = fc_df['forecast_revenue'] * multiplier
        # Kalkulasi Simulasi Batas Atas & Bawah (Confidence Interval)
        if 'lower_ci' in fc_df.columns and 'upper_ci' in fc_df.columns:
            fc_df['sim_lower_ci'] = fc_df['lower_ci'] * multiplier
            fc_df['sim_upper_ci'] = fc_df['upper_ci'] * multiplier
        
        fig_sim = go.Figure()
        
        # 1. Plot Historis (Gunakan 'tanggal_order' sesuai CSV Anda)
        if not hist_df.empty and 'revenue' in hist_df.columns:
            fig_sim.add_trace(go.Scatter(
                x=pd.to_datetime(hist_df['tanggal_order']), y=hist_df['revenue'],
                name='Historis (Aktual)', mode='lines', line=dict(color='#334155', width=2)
            ))
        
        # 2. Plot Confidence Interval (Area Transparan)
        if 'sim_lower_ci' in fc_df.columns and 'sim_upper_ci' in fc_df.columns:
            fig_sim.add_trace(go.Scatter(
                x=pd.concat([pd.to_datetime(fc_df['tanggal']), pd.to_datetime(fc_df['tanggal'])[::-1]]),
                y=pd.concat([fc_df['sim_upper_ci'], fc_df['sim_lower_ci'][::-1]]),
                fill='toself', fillcolor='rgba(227, 6, 19, 0.08)',
                line=dict(color='rgba(255,255,255,0)'),
                name='Confidence Interval', hoverinfo='skip', showlegend=True
            ))
        
        # 3. Plot Forecast Baseline
        fig_sim.add_trace(go.Scatter(
            x=pd.to_datetime(fc_df['tanggal']), y=fc_df['forecast_revenue'],
            name='Forecast Baseline', mode='lines', line=dict(color='#94A3B8', width=2, dash='dot')
        ))
        
        # 4. Plot Simulasi Skenario
        fig_sim.add_trace(go.Scatter(
            x=pd.to_datetime(fc_df['tanggal']), y=fc_df['simulated_revenue'],
            name='Simulasi Skenario', mode='lines+markers', line=dict(color='#E30613', width=3)
        ))
        
        fig_sim.update_layout(
            margin=dict(l=0, r=0, t=20, b=0), height=400,
            plot_bgcolor='white', paper_bgcolor='white', hovermode='x unified',
            legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1, font=dict(color='#475569')),
            xaxis=dict(showgrid=False, linecolor='#E2E8F0', tickformat='%b %Y'),
            yaxis=dict(showgrid=True, gridcolor='#F1F5F9', linecolor='#E2E8F0')
        )
        st.plotly_chart(fig_sim, use_container_width=True, config={'displayModeBar': False})
        
        total_sim = fc_df['simulated_revenue'].sum()
        st.markdown(f"<div style='background: #FEF2F2; color: #E30613; padding: 12px; border-radius: 8px; font-weight: 600; text-align: center;'>Total Proyeksi Pendapatan (Skenario): Rp {total_sim/1_000_000:,.1f} Jt</div>", unsafe_allow_html=True)
    else:
        st.error("Data Forecast tidak valid atau kolom 'forecast_revenue' tidak ditemukan.")

# ==================== 8. PRODUCT PORTFOLIO ====================
st.markdown('<div class="section-header">Product Portfolio Analysis</div>', unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(["🔥 Class A", "⚡ Class B", "🌱 Class C"])

def render_portfolio(df, color):
    if df.empty: return st.info("Data tidak tersedia.")
    c1, c2 = st.columns(2)
    with c1:
        top5 = df.head(5)
        fig = px.bar(top5, x='total_value', y='nama_barang', orientation='h', color_discrete_sequence=[color])
        fig.update_layout(margin=dict(l=0, r=0, t=0, b=0), height=300, plot_bgcolor='white', yaxis=dict(categoryorder='total ascending'))
        fig.update_traces(marker_line_width=0)
        st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})
    with c2:
        fig_pie = px.pie(df.head(5), values='total_value', names='nama_barang', hole=0.6, color_discrete_sequence=px.colors.sequential.Reds_r)
        fig_pie.update_layout(margin=dict(l=0, r=0, t=0, b=0), height=300, showlegend=False)
        fig_pie.update_traces(textposition='inside', textinfo='percent', marker=dict(line=dict(color='#FFFFFF', width=2)))
        st.plotly_chart(fig_pie, use_container_width=True, config={'displayModeBar': False})

with tab1: render_portfolio(data['top_prod'], "#E30613")
with tab2: render_portfolio(data['mid_prod'], "#F59E0B")
with tab3: render_portfolio(data['low_prod'], "#10B981")

# ==================== 9. STRATEGIC DECISIONS ====================
st.markdown('<div class="section-header">Strategic Business Decisions</div>', unsafe_allow_html=True)

bi_tab1, bi_tab2, bi_tab3 = st.tabs(["📦 Bundling Strategies", "🔄 Cross-Selling", "🚨 Priority Actions"])

def render_recs(df, title):
    if df.empty: return st.info(f"Data {title} tidak tersedia.")
    top = df.sort_values('business_score', ascending=False).head(5) if 'business_score' in df.columns else df.head(5)
    for _, row in top.iterrows():
        ant = str(row.get('antecedents', ''))
        con = str(row.get('consequents', ''))
        st.markdown(f"""
        <div class="rec-card">
            <div class="rec-badge">{title} Opportunity</div>
            <div class="rec-title">Beli: {ant[:60]}... ➔ Rekomendasi: {con[:60]}...</div>
            <div class="rec-desc"><b>Strategy:</b> {row.get('business_strategy', 'N/A')} | <b>Priority:</b> {row.get('execution_priority', 'N/A')} | <b>Lift:</b> {row.get('lift', 0):.1f}x</div>
        </div>
        """, unsafe_allow_html=True)

with bi_tab1: render_recs(data['bundles'], "Bundling")
with bi_tab2: render_recs(data['cross_sell'], "Cross-Sell")

with bi_tab3:
    priority_df = data['priority']
    if not priority_df.empty:
        st.dataframe(priority_df, use_container_width=True, height=400)
    else:
        st.warning("Data `decision_priority_action.csv` kosong atau tidak ditemukan.")