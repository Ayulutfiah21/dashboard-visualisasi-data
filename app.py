import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import os

# ==================== 1. KONFIGURASI ====================
st.set_page_config(page_title="EraPhone Retail Analytics", layout="wide", initial_sidebar_state="collapsed")

# Suntikan Tema Bawaan (Light Mode)
st._config.set_option(f"theme.base", "light")
st._config.set_option(f"theme.primaryColor", "#E30613")
st._config.set_option(f"theme.backgroundColor", "#F8FAFC")
st._config.set_option(f"theme.secondaryBackgroundColor", "#FFFFFF")
st._config.set_option(f"theme.textColor", "#0F172A")

# ==================== 2. CSS UI/UX PREMIUM RETAIL ====================
st.markdown("""
<style>
    /* Import FontAwesome untuk Ikon Profesional */
    @import url('https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css');
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    
    /* Sembunyikan toolbar */
    header { visibility: hidden !important; }
    #MainMenu { visibility: hidden !important; }
    footer { visibility: hidden !important; }
    [data-testid="stToolbar"] { display: none !important; }
    
    /* Layout Global */
    html, body, [class*="css"], .stApp { font-family: 'Inter', sans-serif !important; }
    .block-container { padding-top: 1rem !important; max-width: 1400px; }
    
    /* Top Navigation Bar Ritel (VERSI MERAH) */
    .top-nav {
        display: flex; justify-content: space-between; align-items: center;
        background: #E30613; /* Warna Merah */
        padding: 16px 24px; border-radius: 12px;
        box-shadow: 0 4px 15px rgba(227, 6, 19, 0.2); /* Shadow kemerahan */
        margin-bottom: 30px;
        border: 1px solid #C00510;
    }
    
    /* Teks & Ikon di dalam Navbar jadi Putih */
    .nav-logo { display: flex; align-items: center; gap: 12px; font-size: 20px; font-weight: 800; color: #FFFFFF; }
    .nav-logo i { color: #FFFFFF; font-size: 24px; } /* Ikon toko jadi putih */
    
    /* Teks Data Real-time jadi Putih */
    .nav-text { color: #FFFFFF !important; font-size: 14px; font-weight: 500; }
    .nav-text i { color: #FFFFFF; }
    
    /* Badge Toko Buka disesuaikan agar kontras dengan merah */
    .nav-status { 
        background: rgba(255, 255, 255, 0.2); 
        color: #FFFFFF; 
        padding: 6px 12px; border-radius: 20px; 
        font-size: 13px; font-weight: 700; 
        display: flex; align-items: center; gap: 6px;
        backdrop-filter: blur(4px);
    }
    
    /* KPI Grid Modern */
    .kpi-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 20px; margin-bottom: 30px; }
    .kpi-card { 
        background: #FFFFFF; border-radius: 16px; padding: 24px; 
        border: 1px solid rgba(226, 232, 240, 0.6);
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.02);
        display: flex; flex-direction: column; justify-content: space-between;
        transition: all 0.3s ease;
    }
    .kpi-card:hover { transform: translateY(-4px); box-shadow: 0 12px 20px -3px rgba(0, 0, 0, 0.05); }
    .kpi-title { font-size: 13px; font-weight: 600; color: #64748B; text-transform: uppercase; margin-bottom: 12px; display: flex; align-items: center; gap: 8px;}
    .kpi-value { font-size: 30px; font-weight: 800; color: #0F172A; margin-bottom: 8px; line-height: 1.2; }
    
    /* Panel Parameter */
    .param-panel {
        background: #FFFFFF; border-radius: 16px; padding: 24px;
        border: 1px solid rgba(226, 232, 240, 0.6);
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.02); height: 100%;
    }
    .param-title { font-size: 16px; font-weight: 700; color: #0F172A; margin-bottom: 20px; display: flex; align-items: center; gap: 8px; }

    /* Judul Seksi */
    .section-title { font-size: 22px; font-weight: 800; color: #0F172A; margin: 2.5rem 0 1.5rem 0; display: flex; align-items: center; gap: 10px; }
    .section-title i { color: #E30613; }
    
    /* Tab Modern */
    .stTabs [data-baseweb="tab-list"] { gap: 8px; border-bottom: none; }
    .stTabs [data-baseweb="tab"] { background-color: transparent; border: none; padding: 8px 16px; font-weight: 600; color: #64748B; border-radius: 8px; }
    .stTabs [aria-selected="true"] { background-color: #FEE2E2 !important; color: #E30613 !important; }
</style>
""", unsafe_allow_html=True)

# ==================== 3. LOAD DATA ====================
@st.cache_data
def load_all_data():
    files = {
        'tx': 'df_analysis.csv', 'top_prod': 'produk_kelas_A.csv', 'mid_prod': 'produk_kelas_B.csv', 'low_prod': 'produk_kelas_C.csv',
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

# ==================== 4. TOP NAVIGATION BAR ====================
st.markdown("""
<div class="top-nav">
    <div class="nav-logo">
        <i class="fa-solid fa-store"></i>
        EraPhone Retail Intelligence
    </div>
    <div style="display: flex; gap: 15px; align-items: center;">
        <span class="nav-text"><i class="fa-regular fa-calendar"></i> Data Real-time</span>
        <span class="nav-status">
            <i class="fa-solid fa-circle" style="font-size: 8px;"></i> Toko Buka
        </span>
    </div>
</div>
""", unsafe_allow_html=True)

# ==================== 5. KPI CARDS ====================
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
        <div class="kpi-card">
            <div class="kpi-title"><i class="fa-solid fa-wallet" style="color: #E30613;"></i> Total Pendapatan</div>
            <div class="kpi-value">{rev_str}</div>
            <div class="kpi-desc" style="color: #10B981; font-weight: 600;">▲ Pendapatan Kotor</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title"><i class="fa-solid fa-receipt" style="color: #3B82F6;"></i> Total Transaksi</div>
            <div class="kpi-value">{total_tx:,}</div>
            <div class="kpi-desc" style="color: #64748B; font-weight: 500;">Struk berhasil</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title"><i class="fa-solid fa-cart-shopping" style="color: #F59E0B;"></i> Rata-rata Belanja</div>
            <div class="kpi-value">{basket_str}</div>
            <div class="kpi-desc" style="color: #64748B; font-weight: 500;">Per transaksi</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title"><i class="fa-solid fa-boxes-stacked" style="color: #10B981;"></i> Produk & Merek</div>
            <div class="kpi-value">{total_prod} / {total_brands}</div>
            <div class="kpi-desc" style="color: #64748B; font-weight: 500;">SKU / Brand Aktif</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# ==================== 6. GRAFIK & PARAMETER ====================
st.markdown('<div class="section-title"><i class="fa-solid fa-chart-line"></i> Proyeksi Pendapatan & Simulasi</div>', unsafe_allow_html=True)

col_param, col_chart = st.columns([1, 3], gap="large")

with col_param:
    st.markdown("""
    <div class="param-panel">
        <div class="param-title"><i class="fa-solid fa-sliders" style="color: #E30613;"></i> Parameter Simulasi</div>
    </div>
    """, unsafe_allow_html=True)
    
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
        if not hist_df.empty:
            hist_date = 'tanggal_order' if 'tanggal_order' in hist_df.columns else hist_df.columns[0]
            hist_df[hist_date] = pd.to_datetime(hist_df[hist_date]).dt.date
            fig_sim.add_trace(go.Scatter(x=hist_df[hist_date], y=hist_df['revenue'], name='Historis', mode='lines', line=dict(color='#1E293B', width=3), fill='tozeroy', fillcolor='rgba(30, 41, 59, 0.04)', hovertemplate='<b>%{x|%d %B %Y}</b><br>Pendapatan: Rp %{y:,.0f}<extra></extra>'))
        
        if 'lower_ci' in fc_df.columns and 'upper_ci' in fc_df.columns:
            fig_sim.add_trace(go.Scatter(x=pd.concat([pd.Series(fc_df[fc_date]), pd.Series(fc_df[fc_date])[::-1]]), y=pd.concat([fc_df['upper_ci'] * multiplier, (fc_df['lower_ci'] * multiplier)[::-1]]), fill='toself', fillcolor='rgba(227, 6, 19, 0.08)', line=dict(color='rgba(255,255,255,0)'), name='Batas Keyakinan', hoverinfo='skip'))
        
        fig_sim.add_trace(go.Scatter(x=fc_df[fc_date], y=fc_df['forecast_revenue'], name='Prediksi Awal', mode='lines', line=dict(color='#94A3B8', width=2, dash='dot'), hovertemplate='<b>%{x|%d %B %Y}</b><br>Prediksi: Rp %{y:,.0f}<extra></extra>'))
        fig_sim.add_trace(go.Scatter(x=fc_df[fc_date], y=fc_df['simulated'], name='Simulasi', mode='lines+markers', line=dict(color='#E30613', width=3), marker=dict(size=8, symbol='circle'), hovertemplate='<b>%{x|%d %B %Y}</b><br>Simulasi: Rp %{y:,.0f}<extra></extra>'))
        
        fig_sim.update_layout(template="plotly_white", height=400, margin=dict(l=0, r=0, t=10, b=0), plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', legend=dict(orientation='h', yanchor='bottom', y=1.05, xanchor='right', x=1, title=None), hovermode="x unified", xaxis=dict(showgrid=False, tickformat="%d %b", hoverformat="%d %B %Y"), yaxis=dict(showgrid=True, gridcolor='#F1F5F9'))
        st.plotly_chart(fig_sim, use_container_width=True, config={'displayModeBar': False})
    else:
        st.info("Data Forecast tidak ditemukan.")

# ==================== 7. PRODUCT PORTFOLIO ====================
st.markdown('<div class="section-title"><i class="fa-solid fa-layer-group"></i> Portofolio Produk (Pareto ABC)</div>', unsafe_allow_html=True)

tab_a, tab_b, tab_c = st.tabs(["Kelas A (Terlaris)", "Kelas B (Menengah)", "Kelas C (Lambat)"])

def render_abc(df, color):
    if df.empty: return st.info("Data tidak tersedia.")
    c1, c2 = st.columns([2, 1], gap="large")
    with c1:
        x_col = 'total_value' if 'total_value' in df.columns else df.columns[1]
        y_col = 'nama_barang' if 'nama_barang' in df.columns else df.columns[0]
        fig = px.bar(df.head(10), x=x_col, y=y_col, orientation='h', color_discrete_sequence=[color], text=x_col)
        fig.update_traces(texttemplate='Rp %{text:,.0f}', textposition='outside', marker_line_width=0)
        fig.update_layout(template="plotly_white", height=350, margin=dict(l=0, r=0, t=0, b=0), yaxis=dict(categoryorder='total ascending', title=''), xaxis=dict(title=''), plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})
    with c2:
        fig_pie = px.pie(df.head(5), values=x_col, names=y_col, hole=0.6, color_discrete_sequence=px.colors.sequential.Reds_r)
        fig_pie.update_layout(template="plotly_white", height=350, margin=dict(l=0, r=0, t=0, b=0), showlegend=False, plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
        fig_pie.update_traces(textposition='inside', textinfo='percent', textfont=dict(color='white'))
        st.plotly_chart(fig_pie, use_container_width=True, config={'displayModeBar': False})

with tab_a: render_abc(data['top_prod'], "#E30613")
with tab_b: render_abc(data['mid_prod'], "#F59E0B")
with tab_c: render_abc(data['low_prod'], "#10B981")

# ==================== 8. PORTOFOLIO MEREK (BRAND) ====================
st.markdown('<div class="section-title"><i class="fa-solid fa-copyright"></i> Portofolio Merek (Brand)</div>', unsafe_allow_html=True)

# Cek apakah kolom brand ada
if not tx_df.empty and 'brand' in tx_df.columns:
    # Agregasi data per brand
    brand_df = tx_df.groupby('brand').agg(
        total_revenue=('total_value', 'sum'),
        total_qty=('quantity', 'sum') if 'quantity' in tx_df.columns else ('total_value', 'count'),
        unique_products=('nama_barang', 'nunique') if 'nama_barang' in tx_df.columns else ('total_value', 'count')
    ).reset_index()
    
    brand_df = brand_df.sort_values('total_revenue', ascending=False)
    total_brand_rev = brand_df['total_revenue'].sum()
    
    # Hitung persentase kontribusi
    brand_df['pct_contribution'] = (brand_df['total_revenue'] / total_brand_rev) * 100

    # Tampilkan 3 Metrik Utama Brand
    top_brand = brand_df.iloc[0]
    col_b1, col_b2, col_b3 = st.columns(3)
    
    with col_b1:
        st.markdown(f"""
        <div style="background: #FFFFFF; border-radius: 12px; padding: 20px; border: 1px solid #E2E8F0; box-shadow: 0 2px 4px rgba(0,0,0,0.02);">
            <div style="font-size: 13px; color: #64748B; font-weight: 600; text-transform: uppercase;">Merek Teratas</div>
            <div style="font-size: 24px; font-weight: 800; color: #0F172A; margin-top: 8px;">{top_brand['brand']}</div>
            <div style="font-size: 13px; color: #10B981; font-weight: 600; margin-top: 4px;">Rp {top_brand['total_revenue']/1_000_000:,.1f} Jt</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col_b2:
        st.markdown(f"""
        <div style="background: #FFFFFF; border-radius: 12px; padding: 20px; border: 1px solid #E2E8F0; box-shadow: 0 2px 4px rgba(0,0,0,0.02);">
            <div style="font-size: 13px; color: #64748B; font-weight: 600; text-transform: uppercase;">Dominasi Top 3</div>
            <div style="font-size: 24px; font-weight: 800; color: #0F172A; margin-top: 8px;">{brand_df.head(3)['pct_contribution'].sum():.1f}%</div>
            <div style="font-size: 13px; color: #64748B; font-weight: 500; margin-top: 4px;">Dari total pendapatan</div>
        </div>
        """, unsafe_allow_html=True)

    with col_b3:
        avg_brand_rev = brand_df['total_revenue'].mean()
        st.markdown(f"""
        <div style="background: #FFFFFF; border-radius: 12px; padding: 20px; border: 1px solid #E2E8F0; box-shadow: 0 2px 4px rgba(0,0,0,0.02);">
            <div style="font-size: 13px; color: #64748B; font-weight: 600; text-transform: uppercase;">Rata-rata / Merek</div>
            <div style="font-size: 24px; font-weight: 800; color: #0F172A; margin-top: 8px;">Rp {avg_brand_rev/1_000_000:,.1f} Jt</div>
            <div style="font-size: 13px; color: #64748B; font-weight: 500; margin-top: 4px;">{len(brand_df)} merek terdaftar</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Grafik Portofolio Brand
    col_b_chart1, col_b_chart2 = st.columns([1.5, 1], gap="large")
    
    with col_b_chart1:
        # Bar Chart Top 10 Brand
        top_10_brands = brand_df.head(10)
        fig_brand = px.bar(
            top_10_brands, x='total_revenue', y='brand', orientation='h',
            color_discrete_sequence=['#0EA5E9'], text='total_revenue'
        )
        fig_brand.update_traces(texttemplate='Rp %{text:,.0f}', textposition='outside', marker_line_width=0)
        fig_brand.update_layout(
            template="plotly_white", height=350, margin=dict(l=0, r=0, t=0, b=0),
            yaxis=dict(categoryorder='total ascending', title='', tickfont=dict(size=12, color='#1E293B')),
            xaxis=dict(title='', showgrid=True, gridcolor='#F1F5F9'),
            plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)'
        )
        st.plotly_chart(fig_brand, use_container_width=True, config={'displayModeBar': False})
        
    with col_b_chart2:
        # Treemap Top 10 Brand (Visualisasi Proporsi yang lebih informatif dari Pie)
        fig_treemap = px.treemap(
            top_10_brands, path=['brand'], values='total_revenue',
            color='pct_contribution', color_continuous_scale='Blues'
        )
        fig_treemap.update_layout(
            template="plotly_white", height=350, margin=dict(l=0, r=0, t=0, b=0),
            plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)'
        )
        fig_treemap.update_traces(textinfo="label+percent entry", textfont=dict(size=14))
        st.plotly_chart(fig_treemap, use_container_width=True, config={'displayModeBar': False})
else:
    st.warning("Data merek (kolom 'brand') tidak ditemukan dalam df_analysis.csv.")

# ==================== 8. BUNDLING & CROSS-SELL (MODAL) ====================
st.markdown('<div class="section-title"><i class="fa-solid fa-tags"></i> Peluang Penjualan Tambahan</div>', unsafe_allow_html=True)

@st.dialog("Detail Rekomendasi Produk", width="large")
def show_detail_modal(row, type_title):
    st.markdown(f"### {type_title}")
    st.markdown("**Pelanggan Membeli Produk Ini:**")
    st.info(row.get('antecedents', 'Tidak ada data'))
    st.markdown("**Sistem Menyarankan untuk Menawarkan Ini:**")
    st.success(row.get('consequents', 'Tidak ada data'))
    st.markdown("---")
    col1, col2 = st.columns(2)
    with col1: st.metric("Tingkat Keyakinan (Confidence)", f"{row.get('confidence', 0)*100:.1f}%")
    with col2: st.metric("Potensi Kenaikan (Lift)", f"{row.get('lift', 0):.1f}x Lipat")
    st.caption(f"**Strategi Bisnis:** {row.get('business_strategy', 'N/A')} | **Prioritas:** {row.get('execution_priority', 'N/A')}")

def render_recs_retail(df, tab_key):
    if df.empty: return st.info("Data tidak tersedia.")
    top_items = df.sort_values('business_score', ascending=False).head(6) if 'business_score' in df.columns else df.head(6)
    cols = st.columns(3, gap="medium")
    for idx, (_, row) in enumerate(top_items.iterrows()):
        ant = str(row.get('antecedents', '')); con = str(row.get('consequents', '')); lift = row.get('lift', 0)
        ant_short = ant[:35] + "..." if len(ant) > 35 else ant
        con_short = con[:35] + "..." if len(con) > 35 else con
        
        with cols[idx % 3]:
            st.markdown(f"""
            <div style="background: #FFFFFF; border-radius: 12px; padding: 20px; margin-bottom: 8px; box-shadow: 0 4px 10px rgba(0,0,0,0.04); border: 1px solid #E2E8F0;">
                <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 12px;">
                    <span style="background: #FFFBEB; color: #D97706; padding: 4px 10px; border-radius: 6px; font-size: 12px; font-weight: 700; border: 1px solid #FDE68A;"><i class="fa-solid fa-bolt"></i> Peluang {lift:.1f}x</span>
                </div>
                <div style="font-size: 13px; color: #64748B; margin-bottom: 4px;">Pelanggan membeli:</div>
                <div style="font-size: 14px; font-weight: 700; color: #1E293B; margin-bottom: 12px; line-height: 1.4; height: 40px; overflow: hidden;">{ant_short}</div>
                <div style="font-size: 13px; color: #E30613; font-weight: 600; margin-bottom: 4px;"><i class="fa-solid fa-arrow-right"></i> Tawarkan:</div>
                <div style="font-size: 14px; font-weight: 800; color: #0F172A; line-height: 1.4; height: 40px; overflow: hidden;">{con_short}</div>
            </div>
            """, unsafe_allow_html=True)
            if st.button("🔍 Lihat Detail", key=f"btn_{tab_key}_{idx}", use_container_width=True):
                show_detail_modal(row, f"Peluang {tab_key}")

bi_tab1, bi_tab2 = st.tabs(["Paket Bundling (Hemat)", "Rekomendasi Cross-Selling"])
with bi_tab1: render_recs_retail(data['bundles'], "Bundling")
with bi_tab2: render_recs_retail(data['cross_sell'], "Cross-Selling")