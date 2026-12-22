import os
import io
import streamlit as st
import pandas as pd
import numpy as np
import numpy_financial as npf
import plotly.express as px
import plotly.graph_objects as go
from google import genai

st.set_page_config(page_title="Navagro Global Product Launch & CapEx Analyzer", layout="wide")

# --- CUSTOM GREEN & BLUE CORPORATE UI STYLING ---
st.markdown("""
<style>
    .navagro-banner {
        background: linear-gradient(90deg, #1B5E20 0%, #0D47A1 100%);
        padding: 20px 26px;
        border-radius: 10px;
        color: #FFFFFF;
        margin-bottom: 18px;
        box-shadow: 0 4px 12px rgba(13, 71, 161, 0.15);
    }
    .navagro-banner h1 {
        color: #FFFFFF !important;
        font-size: 1.8rem !important;
        margin: 0 0 6px 0 !important;
        padding: 0 !important;
    }
    .navagro-banner p {
        color: #E3F2FD !important;
        font-size: 0.98rem !important;
        margin: 0 !important;
    }
    .logo-box {
        background-color: #FFFFFF;
        padding: 12px 16px;
        border-radius: 10px;
        border: 2px solid #0D47A1;
        box-shadow: 0 3px 10px rgba(0, 0, 0, 0.08);
        display: flex;
        align-items: center;
        justify-content: center;
    }
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #C5D9ED;
        border-left: 5px solid #0D47A1;
        border-top: 2px solid #1B5E20;
        padding: 14px 18px;
        border-radius: 8px;
        box-shadow: 0 2px 6px rgba(11, 37, 69, 0.06);
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        background-color: #E3F2FD !important;
        border-bottom: 3px solid #1B5E20 !important;
        color: #0D47A1 !important;
        font-weight: 700 !important;
    }
    .verdict-go {
        background: linear-gradient(90deg, #E8F5E9 0%, #E3F2FD 100%);
        border-left: 6px solid #1B5E20;
        border-right: 6px solid #0D47A1;
        color: #0B2545;
        padding: 14px 18px;
        border-radius: 8px;
        font-weight: 600;
        margin-bottom: 16px;
    }
    .verdict-review {
        background-color: #FFF8E1;
        border-left: 6px solid #F57F17;
        color: #8D4004;
        padding: 14px 18px;
        border-radius: 8px;
        font-weight: 600;
        margin-bottom: 16px;
    }
</style>
""", unsafe_allow_html=True)

# --- AUTO-DETECT COMPANY LOGO & READ RAW BYTES FOR MAXIMUM SHARPNESS ---
logo_bytes = None
for candidate in ["logo.png", "logo.jpg", "logo.jpeg", "Logo.png", "LOGO.png", "navagro new logo 30-11-26.png"]:
    if os.path.exists(candidate):
        with open(candidate, "rb") as f:
            logo_bytes = f.read()
        break

# --- CORPORATE HEADER WITH LARGE SHARP LOGO + GREEN & BLUE BANNER ---
head_col1, head_col2 = st.columns([0.24, 0.76], vertical_alignment="center")
with head_col1:
    if logo_bytes:
        st.markdown('<div class="logo-box">', unsafe_allow_html=True)
        st.image(logo_bytes, width="stretch")
        st.markdown('</div>', unsafe_allow_html=True)
with head_col2:
    st.markdown("""
    <div class="navagro-banner">
        <h1>Navagro Global Product Launch & CapEx Portal</h1>
        <p>Global Product Management (GPM) Decision System | Commercial Cash Flows, Country CapEx & Gemini AI Strategy</p>
    </div>
    """, unsafe_allow_html=True)

# ==============================================================================
# DEFAULT COMMERCIAL & CREDIT DATA (28 COUNTRIES / TERRITORIES)
# ==============================================================================
DEFAULT_COUNTRIES = [
    ["Wave 1", "Caribbean & Guianas", "Guyana", "PTCCB", "Formulated GLP + CFS", 185000, 0.02, 0.15, 0.04, 42.0, 9700, "Miller / Trade Credit (90d)", 90, 60, 30],
    ["Wave 1", "Caribbean & Guianas", "Suriname", "Min. Agric. (LVV)", "Formulated GLP + CFS", 65000, 0.02, 0.15, 0.03, 42.0, 4400, "Miller / Trade Credit (90d)", 90, 60, 30],
    ["Wave 1", "Caribbean & Guianas", "Dominican Republic", "Min. Agricultura", "Formulated GLP + CFS", 180000, 0.02, 0.18, 0.04, 44.0, 7000, "LATAM Crop Credit (120d)", 120, 60, 30],
    ["Wave 1", "Caribbean & Guianas", "Trinidad, Jamaica & Belize", "National PCBs", "Formulated GLP + CFS", 35000, 0.02, 0.20, 0.02, 40.0, 4000, "Standard Trade (60d)", 60, 60, 30],
    ["Wave 1", "West Africa (ECOWAS)", "Nigeria", "NAFDAC", "Formulated GLP + CFS", 4500000, 0.02, 0.12, 0.07, 28.0, 20500, "Advance / Confirmed LC (0d)", 0, 75, 30],
    ["Wave 1", "West Africa (ECOWAS)", "Ghana", "EPA Ghana", "Formulated GLP + CFS", 350000, 0.02, 0.14, 0.06, 28.0, 10200, "Sight LC / Short Credit (30d)", 30, 60, 30],
    ["Wave 1", "West Africa (ECOWAS)", "Sahelian States (CSP)", "CSP Committee", "Formulated GLP + CFS", 3650000, 0.02, 0.12, 0.06, 27.5, 25300, "Sight LC / Short Credit (30d)", 30, 75, 30],
    ["Wave 1", "East & Southern Africa", "Tanzania", "TPHPA", "Formulated GLP + CFS", 1100000, 0.02, 0.15, 0.06, 28.0, 17500, "Sight LC / Short Credit (30d)", 30, 60, 30],
    ["Wave 1", "East & Southern Africa", "Madagascar", "Min. Agric.", "Formulated GLP + CFS", 1500000, 0.02, 0.16, 0.05, 27.5, 10500, "Advance / Sight LC (0d)", 0, 75, 30],
    ["Wave 1", "East & Southern Africa", "Uganda & Mozambique", "National Authorities", "Formulated GLP + CFS", 300000, 0.02, 0.15, 0.05, 28.0, 5200, "Sight LC / Short Credit (30d)", 30, 60, 30],
    ["Wave 1", "Middle East & Central Asia", "Iraq", "Min. of Agriculture", "Formulated GLP + CFS", 90000, 0.02, 0.22, 0.03, 36.0, 12800, "Tender LC / Advance (0d)", 0, 60, 30],
    ["Wave 1", "Middle East & Central Asia", "Uzbekistan & Kazakhstan", "State Chem. Comm.", "Formulated GLP + CFS", 110000, 0.02, 0.20, 0.04, 35.0, 13500, "Advance / Sight LC (15d)", 15, 60, 30],
    ["Wave 1", "Middle East & Central Asia", "Egypt", "APC", "Formulated GLP + CFS", 450000, 0.02, 0.18, 0.04, 34.0, 30000, "LC 60 Days", 60, 60, 30],
    ["Wave 1B", "Central America", "Panama", "MIDA", "Formulated GLP + TC COA", 85000, 0.02, 0.20, 0.03, 42.0, 7200, "LATAM Crop Credit (120d)", 120, 60, 30],
    ["Wave 1B", "Central America", "Nicaragua", "IPSA", "Formulated + Basic TC", 95000, 0.02, 0.18, 0.04, 41.0, 10400, "LATAM Crop Credit (120d)", 120, 60, 30],
    ["Wave 1B", "Central America", "Honduras & El Salvador", "SENASA / MAG", "Formulated + Basic TC", 40000, 0.02, 0.18, 0.04, 41.0, 6300, "LATAM Crop Credit (120d)", 120, 60, 30],
    ["Wave 1B", "Southeast Asia (Frontier)", "Myanmar", "PPD", "Formulated GLP + CFS", 7000000, 0.02, 0.14, 0.05, 26.0, 4400, "Border TT / Advance (0d)", 0, 60, 30],
    ["Wave 1B", "Southeast Asia (Frontier)", "Cambodia", "MAFF", "Formulated GLP + CFS", 3400000, 0.02, 0.15, 0.06, 26.5, 9600, "Short Trade Credit (30d)", 30, 60, 30],
    ["Wave 1B", "Southeast Asia (Frontier)", "Laos", "DOA", "Formulated GLP + CFS", 800000, 0.02, 0.15, 0.05, 26.5, 4400, "Short Trade Credit (30d)", 30, 60, 30],
    ["Wave 2", "Andean + Venezuela", "Colombia", "ICA / ANLA / INS", "Mandatory 2x TC 5-Batch", 627000, 0.02, 0.22, 0.04, 45.0, 18800, "LATAM Crop Credit (150d)", 150, 75, 30],
    ["Wave 2", "Andean + Venezuela", "Peru", "SENASA / DIGESA", "Mandatory 2x TC 5-Batch", 438000, 0.02, 0.20, 0.04, 45.0, 17800, "LATAM Crop Credit (150d)", 150, 75, 30],
    ["Wave 2", "Andean + Venezuela", "Ecuador", "AGROCALIDAD", "Mandatory 2x TC 5-Batch", 350000, 0.02, 0.18, 0.04, 44.0, 8650, "LATAM Crop Credit (120d)", 120, 60, 30],
    ["Wave 2", "Andean + Venezuela", "Venezuela", "INSAI", "Mandatory TC 5-Batch", 135000, 0.02, 0.16, 0.03, 44.0, 8650, "USD / USDT Advance (0d)", 0, 60, 30],
    ["Wave 3", "Tier-2 Giants (Hold)", "Brazil", "MAPA / IBAMA / ANVISA", "Full Tier-2 TC + Local Tox", 1600000, 0.02, 0.25, 0.05, 32.0, 250000, "Safra Crop Credit (180d)", 180, 90, 30],
    ["Wave 3", "Tier-2 Giants (Hold)", "Vietnam", "PPD", "Full Tier-2 TC + IP Hold", 7100000, 0.02, 0.16, 0.04, 29.0, 90000, "Distributor Credit (60d)", 60, 60, 30],
    ["Wave 3", "Tier-2 Giants (Hold)", "Indonesia", "Kementan", "Full Tier-2 TC + IP Hold", 10200000, 0.02, 0.18, 0.04, 30.0, 95000, "Distributor Credit (60d)", 60, 60, 30],
    ["Wave 3", "Tier-2 Giants (Hold)", "Thailand", "DOA", "Full Tier-2 TC + IP Hold", 9500000, 0.02, 0.16, 0.03, 29.0, 90000, "Distributor Credit (60d)", 60, 60, 30],
    ["Wave 3", "Tier-2 Giants (Hold)", "Philippines", "FPA", "Full Tier-2 TC + IP Hold", 4800000, 0.02, 0.18, 0.04, 43.0, 80000, "Distributor Credit (60d)", 60, 60, 30],
]

COLUMNS = [
    "Entry Wave", "Region", "Country / Territory", "Regulatory Authority",
    "Dossier Requirement", "Total Crop Area (Ha)", "Target Share",
    "Top Competitor Share", "Real Market Growth", "CIF Export Price (\$/L)",
    "Reg & Trial CapEx (\$)", "Payment Profile", "DSO (Days)", "DIO (Days)", "DPO (Days)"
]

DEFAULT_CAPEX_MARKET = [
    ["Guyana", "Wave 1", 20.0, 52.0, 2026, 203.5, 2028, 52.5, 220.0, 15.0, 42.0, 1.42, 12.0],
    ["Suriname", "Wave 1", 20.0, 52.0, 2026, 71.5, 2028, 52.5, 76.0, 15.0, 42.0, 0.50, 12.0],
    ["Dominican Republic", "Wave 1", 22.0, 56.0, 2026, 198.0, 2028, 56.5, 214.0, 18.0, 44.0, 1.39, 13.0],
    ["Nigeria", "Wave 1", 18.0, 34.0, 2026, 4950.0, 2028, 34.5, 5667.0, 12.0, 28.0, 34.65, 16.0],
    ["CSP Sahel (9 Countries)", "Wave 1", 18.0, 33.5, 2026, 4015.0, 2028, 34.0, 4511.0, 12.0, 27.5, 28.11, 15.0],
    ["Tanzania", "Wave 1", 18.0, 34.0, 2026, 1210.0, 2028, 34.5, 1359.0, 15.0, 28.0, 8.47, 15.0],
    ["Madagascar", "Wave 1", 18.0, 33.5, 2026, 1650.0, 2028, 34.0, 1819.0, 16.0, 27.5, 11.55, 15.0],
    ["Nicaragua", "Wave 1B", 20.0, 51.0, 2026, 104.5, 2028, 51.5, 113.0, 18.0, 41.0, 0.73, 13.5],
    ["Honduras & El Salvador", "Wave 1B", 20.0, 51.0, 2026, 44.0, 2028, 51.5, 47.6, 18.0, 41.0, 0.31, 13.5],
    ["Myanmar", "Wave 1B", 15.0, 30.5, 2026, 7700.0, 2028, 31.0, 8489.0, 14.0, 26.0, 53.90, 15.0],
    ["Cambodia", "Wave 1B", 15.0, 31.0, 2026, 3740.0, 2028, 31.5, 4202.0, 15.0, 26.5, 26.18, 14.0],
    ["Colombia", "Wave 2", 22.0, 62.0, 2026, 689.7, 2030, 58.0, 806.9, 22.0, 45.0, 4.83, 12.5],
    ["Peru", "Wave 2", 22.0, 62.0, 2026, 481.8, 2030, 58.0, 563.6, 20.0, 45.0, 3.37, 12.5],
    ["Ecuador", "Wave 2", 20.0, 58.0, 2026, 385.0, 2030, 55.0, 450.4, 18.0, 44.0, 2.70, 13.0],
    ["Venezuela", "Wave 2", 20.0, 56.0, 2026, 148.5, 2030, 55.0, 167.1, 16.0, 44.0, 1.04, 18.0],
    ["Brazil", "Wave 3", 22.0, 45.0, 2026, 1760.0, 2030, 41.0, 2139.0, 25.0, 32.0, 12.32, 13.0],
]

CAPEX_MARKET_COLS = [
    "Country", "Wave", "Distributor Margin (%)", "Current Market Price @ Dist. (\$/L)",
    "Price Year", "Current Market Vol (000' Kg/Ltr)", "Navagro Entry Year",
    "Projected Market Price @ Dist. (\$/L)", "Projected Market Vol (000' Kg/Ltr)",
    "Top Competitor Share (%)", "Navagro Price 1st Yr (\$/L)",
    "Navagro Vol 1st Yr (000' Kg/Ltr)", "WACC (%)"
]

DEFAULT_CAPEX_COSTS = [
    ["Guyana", 500, 1000, 4500, 0, 2700, 2500],
    ["Suriname", 0, 500, 0, 0, 2400, 2000],
    ["Dominican Republic", 500, 1000, 0, 0, 3500, 3500],
    ["Nigeria", 1000, 1500, 11000, 0, 5000, 4500],
    ["CSP Sahel (9 Countries)", 1000, 1500, 13000, 0, 6300, 6000],
    ["Tanzania", 500, 1000, 10000, 0, 4000, 3500],
    ["Madagascar", 500, 1000, 4500, 0, 3000, 3000],
    ["Nicaragua", 500, 1000, 3400, 0, 3500, 3500],
    ["Honduras & El Salvador", 0, 500, 0, 0, 3300, 3000],
    ["Myanmar", 500, 1000, 1900, 0, 1250, 1250],
    ["Cambodia", 500, 1000, 4000, 0, 2800, 2800],
    ["Colombia", 1500, 2000, 6000, 0, 6300, 6500],
    ["Peru", 1500, 2000, 6000, 0, 5800, 6000],
    ["Ecuador", 1000, 1000, 3000, 0, 2900, 2750],
    ["Venezuela", 1000, 1000, 3000, 0, 2900, 2750],
    ["Brazil", 5000, 15000, 120000, 25000, 55000, 30000],
]

CAPEX_COST_COLS = [
    "Country", "Patent Search (\$)", "GLP / Data Gen (\$)", "Field Trials (\$)",
    "Data Compensation (\$)", "Govt Reg & Legalization (\$)", "Other / Agent Costs (\$)"
]

def compute_payback(cash_flows):
    cum_cf = 0.0
    for year_idx, cf in enumerate(cash_flows):
        prev_cum = cum_cf
        cum_cf += cf
        if year_idx > 0 and cum_cf >= 0:
            if cf > 0:
                return round((year_idx - 1) + abs(prev_cum) / cf, 2)
            return float(year_idx)
    return None

# --- CLEAN COLLAPSIBLE SIDEBAR WITH LARGE SHARP LOGO ---
with st.sidebar:
    if logo_bytes:
        st.markdown('<div class="logo-box" style="margin-bottom: 14px;">', unsafe_allow_html=True)
        st.image(logo_bytes, width="stretch")
        st.markdown('</div>', unsafe_allow_html=True)

    with st.expander("🔑 1. AI & Product Metadata", expanded=True):
        api_key = st.text_input("Gemini API Key (AQ... or AIza...)", type="password")
        product_name = st.text_input("Molecule / Product", "Florpyrauxifen-Benzyl 2.13% + Cyhalofop-Butyl 10.64% EC")
        gpm_lead = st.text_input("GPM Project Owner", "Navagro Global Product Management")
    
    with st.expander("💲 2. Pricing, Formulation & COGS", expanded=True):
        cif_export_price = st.number_input("CIF Export Price / Selling Price (\$/L)", value=32.0, step=0.5)
        override_country_price = st.checkbox("Apply Global CIF Export Price to All Countries", value=False)
        cif_cogs = st.number_input("CIF COGS (\$ / Liter)", value=19.0, step=0.5)
        dose_rate = st.number_input("Dose Rate (Liters / Ha)", value=1.1, step=0.1)
        ai1_gl = st.number_input("AI-1 Active Content (g/L)", value=25.0, step=1.0)
        ai2_gl = st.number_input("AI-2 Active Content (g/L)", value=125.0, step=5.0)
        sga_pct = st.slider("SG&A & Marketing (% Rev)", 0.0, 25.0, 8.0) / 100
        glp_global_cost = st.number_input("Central OECD-GLP Package (\$)", value=15000, step=1000)

    with st.expander("🏦 3. Capital, Tax & Ramp-Up", expanded=False):
        wacc = st.slider("Global Default WACC (%)", 5.0, 25.0, 12.0) / 100
        wc_apr = st.slider("Working Capital Financing APR (%)", 2.0, 20.0, 9.0) / 100
        tax_rate = st.slider("Effective Corporate Tax (%)", 0.0, 35.0, 0.0) / 100
        y1_ramp = st.slider("Year 1 Ramp (% Steady State)", 10, 100, 35) / 100
        y2_ramp = st.slider("Year 2 Ramp (% Steady State)", 20, 100, 70) / 100
        y3_ramp = st.slider("Year 3 Ramp (% Steady State)", 50, 150, 100) / 100

    with st.expander("🎚️ 4. Live Stress-Test Sliders", expanded=False):
        share_mult = st.slider("Market Share Multiplier (1.0x = Base)", 0.5, 2.5, 1.0, 0.25)
        price_shock = st.slider("CIF Selling Price Sensitivity (%)", -25, 25, 0) / 100
        cogs_shock = st.slider("CIF COGS Sensitivity (%)", -25, 25, 0) / 100

    with st.expander("📂 5. Upload Custom Excel", expanded=False):
        uploaded_file = st.file_uploader("Upload Country Table (.xlsx)", type=["xlsx"])

if uploaded_file is not None:
    try:
        raw_df = pd.read_excel(uploaded_file)
    except Exception as e:
        st.error(f"Could not read Excel file: {e}")
        raw_df = pd.DataFrame(DEFAULT_COUNTRIES, columns=COLUMNS)
else:
    raw_df = pd.DataFrame(DEFAULT_COUNTRIES, columns=COLUMNS)

if "country_df" not in st.session_state or uploaded_file is not None:
    st.session_state.country_df = raw_df.copy()
if "capex_mkt_df" not in st.session_state:
    st.session_state.capex_mkt_df = pd.DataFrame(DEFAULT_CAPEX_MARKET, columns=CAPEX_MARKET_COLS)
if "capex_cost_df" not in st.session_state:
    st.session_state.capex_cost_df = pd.DataFrame(DEFAULT_CAPEX_COSTS, columns=CAPEX_COST_COLS)

def run_financial_model(df_input):
    eff_cogs = cif_cogs * (1 + cogs_shock)
    calc_rows = []
    port_cf0 = -(df_input["Reg & Trial CapEx (\$)"].sum() + glp_global_cost)
    port_cfs = [port_cf0, 0.0, 0.0, 0.0]

    for _, r in df_input.iterrows():
        area = float(r["Total Crop Area (Ha)"])
        share = float(r["Target Share"]) * share_mult
        comp_share = float(r.get("Top Competitor Share", 0.15))
        real_growth = float(r.get("Real Market Growth", 0.04))
        
        base_price = cif_export_price if override_country_price else float(r["CIF Export Price (\$/L)"])
        price = base_price * (1 + price_shock)
        
        capex = float(r["Reg & Trial CapEx (\$)"])
        dso, dio, dpo = float(r["DSO (Days)"]), float(r["DIO (Days)"]), float(r["DPO (Days)"])

        rel_mkt_share_pct = (share / comp_share * 100) if comp_share > 0 else 0.0
        treated_ha = area * share
        steady_vol = treated_ha * dose_rate
        total_mkt_vol = area * dose_rate
        total_mkt_size_usd = total_mkt_vol * price
        steady_rev = steady_vol * price

        ccc = dso + dio - dpo
        contrib_after_sga = price * (1 - sga_pct) - eff_cogs
        be_vol = (capex / contrib_after_sga) if contrib_after_sga > 0 else np.nan

        ramp_factors = [
            y1_ramp,
            y2_ramp * (1 + real_growth),
            y3_ramp * ((1 + real_growth) ** 2)
        ]
        prev_nwc = 0.0
        yr_cfs = [-capex]
        yr_ebitdas = []
        yr_fin_costs = []
        yr_nwcs = []
        yr_revs = []
        yr_vols = []

        for idx, rf in enumerate(ramp_factors):
            vol_y = steady_vol * rf
            rev_y = vol_y * price
            cogs_y = vol_y * eff_cogs
            ebitda_y = rev_y - cogs_y - (rev_y * sga_pct)

            end_nwc = (rev_y * (dso / 365.0)) + (cogs_y * (dio / 365.0)) - (cogs_y * (dpo / 365.0))
            avg_nwc = (prev_nwc + end_nwc) / 2.0
            fin_cost_y = max(0.0, avg_nwc) * wc_apr
            delta_nwc = end_nwc - prev_nwc

            tax_y = max(0.0, ebitda_y - fin_cost_y) * tax_rate
            fcf_y = ebitda_y - fin_cost_y - tax_y - delta_nwc

            yr_vols.append(vol_y)
            yr_revs.append(rev_y)
            yr_ebitdas.append(ebitda_y)
            yr_fin_costs.append(fin_cost_y)
            yr_nwcs.append(end_nwc)
            yr_cfs.append(fcf_y)
            port_cfs[idx + 1] += fcf_y
            prev_nwc = end_nwc

        c_npv = npf.npv(wacc, yr_cfs)
        c_irr = npf.irr(yr_cfs)
        c_payback = compute_payback(yr_cfs)

        cum_vol = 0.0
        be_period_yrs = None
        for y_i, v_y in enumerate(yr_vols):
            prev_v = cum_vol
            cum_vol += v_y
            if not np.isnan(be_vol) and cum_vol >= be_vol and v_y > 0:
                be_period_yrs = round(y_i + (be_vol - prev_v) / v_y, 2)
                break

        net_margin_pct = ((sum(yr_ebitdas) - sum(yr_fin_costs)) / sum(yr_revs) * 100) if sum(yr_revs) > 0 else 0.0

        calc_rows.append({
            "Entry Wave": r["Entry Wave"],
            "Region": r["Region"],
            "Country": r["Country / Territory"],
            "Payment Profile": r["Payment Profile"],
            "CCC (Days)": ccc,
            "CIF Export Price (\$/L)": round(price, 2),
            "Target Share (%)": round(share * 100, 2),
            "Rel. Market Share (%)": round(rel_mkt_share_pct, 1),
            "Real Growth (%)": round(real_growth * 100, 1),
            "Steady Vol (L)": round(steady_vol, 0),
            "Total Mkt Size (\$)": round(total_mkt_size_usd, 0),
            "Steady Rev (\$)": round(steady_rev, 0),
            "Net Margin (%)": round(net_margin_pct, 1),
            "Reg CapEx (\$)": capex,
            "Break-Even Vol (L)": round(be_vol, 0) if not np.isnan(be_vol) else 0,
            "Break-Even Period (Yrs)": be_period_yrs if be_period_yrs is not None else "> 3.0",
            "Payback Period (Yrs)": c_payback if c_payback is not None else "> 3.0",
            "Payback_Num": c_payback if c_payback is not None else 999.0,
            "Y1 Net CF (\$)": round(yr_cfs[1], 0),
            "Y2 Net CF (\$)": round(yr_cfs[2], 0),
            "Y3 Net CF (\$)": round(yr_cfs[3], 0),
            "Y3 End NWC (\$)": round(yr_nwcs[2], 0),
            "3-Yr Fin. Cost (\$)": round(sum(yr_fin_costs), 0),
            "3-Yr Cum. EBITDA (\$)": round(sum(yr_ebitdas), 0),
            "3-Yr Cum. Net CF (\$)": round(sum(yr_cfs), 0),
            "Country NPV (\$)": round(c_npv, 0),
            "Country IRR (%)": round(c_irr * 100, 1) if (c_irr is not None and not np.isnan(c_irr)) else 0.0,
        })

    return pd.DataFrame(calc_rows), port_cfs

res_df, portfolio_cfs = run_financial_model(st.session_state.country_df)

port_npv = npf.npv(wacc, portfolio_cfs)
port_irr = npf.irr(portfolio_cfs)
port_payback = compute_payback(portfolio_cfs)

total_capex = -portfolio_cfs[0]
total_mkt_size = res_df["Total Mkt Size (\$)"].sum()
total_steady_rev = res_df["Steady Rev (\$)"].sum()
avg_export_price = (total_steady_rev / res_df["Steady Vol (L)"].sum()) if res_df["Steady Vol (L)"].sum() > 0 else 0
eff_cogs_val = cif_cogs * (1 + cogs_shock)
port_contrib_per_l = avg_export_price * (1 - sga_pct) - eff_cogs_val
port_be_vol = (total_capex / port_contrib_per_l) if port_contrib_per_l > 0 else 0
port_be_rev = port_be_vol * avg_export_price

weighted_rel_share = (res_df["Rel. Market Share (%)"] * res_df["Steady Rev (\$)"]).sum() / total_steady_rev if total_steady_rev > 0 else 0
weighted_real_growth = (res_df["Real Growth (%)"] * res_df["Total Mkt Size (\$)"]).sum() / total_mkt_size if total_mkt_size > 0 else 0
total_3yr_ebitda = res_df["3-Yr Cum. EBITDA (\$)"].sum()
total_3yr_fin_cost = res_df["3-Yr Fin. Cost (\$)"].sum()
total_3yr_rev = res_df["Steady Rev (\$)"].sum() * (y1_ramp + y2_ramp + y3_ramp)
port_net_margin = ((total_3yr_ebitda - total_3yr_fin_cost) / total_3yr_rev * 100) if total_3yr_rev > 0 else 0
port_ebitda_margin = (total_3yr_ebitda / total_3yr_rev * 100) if total_3yr_rev > 0 else 0

tab_dash, tab_capex, tab_data, tab_sens, tab_glp, tab_ai = st.tabs([
    "📋 1. Executive Summary Dashboard",
    "🏗️ 2. Detailed Country CapEx & Market Entry",
    "🌍 3. Global Commercial & NWC Model",
    "🎚️ 4. Sensitivity & Wave Analysis",
    "🧪 5. GLP Roadmap & GPM Gate",
    "🤖 6. Gemini AI Risk & Strategy"
])

# ==============================================================================
# TAB 1: EXECUTIVE SUMMARY DASHBOARD
# ==============================================================================
with tab_dash:
    is_go = port_npv > 0 and (port_payback or 99) <= 3.0
    if is_go:
        st.markdown(f'<div class="verdict-go">✅ GPM EXECUTIVE VERDICT: GO FOR LAUNCH — {product_name} delivers \${port_npv:,.0f} NPV ({port_irr*100:.1f}% IRR) with a {port_payback}-year payback (within 3.0-yr corporate hurdle).</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="verdict-review">⚠️ GPM EXECUTIVE VERDICT: CONDITIONAL / REVIEW — {product_name} requires wave phasing or credit optimization to meet the 3.0-year payback hurdle.</div>', unsafe_allow_html=True)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Project NPV (@ WACC)", f"\${port_npv:,.0f}", delta="Value Accretive" if port_npv > 0 else "Negative NPV")
    m2.metric("Project IRR (%)", f"{port_irr*100:.1f}%" if not np.isnan(port_irr) else "N/A", delta=f"vs {wacc*100:.1f}% WACC")
    m3.metric("Payback Period", f"{port_payback} Yrs" if port_payback else "> 3.0 Yrs", delta="Target: <= 3.0 Yrs")
    m4.metric("Global Break-Even Volume", f"{port_be_vol:,.0f} L", delta=f"\${port_be_rev:,.0f} Rev")

    m5, m6, m7, m8 = st.columns(4)
    m5.metric("Relative Market Share %", f"{weighted_rel_share:.1f}%", help="Our Market Share / Largest Competitor Share")
    m6.metric("Real Market Growth %", f"{weighted_real_growth:.1f}%", help="Weighted annual served market volume growth")
    m7.metric("Net Margin % (After NWC Int.)", f"{port_net_margin:.1f}%", delta=f"EBITDA: {port_ebitda_margin:.1f}%")
    m8.metric("Avg. CIF Export Price", f"\${avg_export_price:.2f} / L", delta=f"Steady Rev: \${total_steady_rev:,.0f}")

    st.divider()
    col_left, col_right = st.columns([1.0, 1.3])

    with col_left:
        st.subheader("GPM CapEx & Commercial Summary Card")
        summary_card = pd.DataFrame([
            ["Product / Molecule", product_name],
            ["Total Investment (GLP + Reg. CapEx)", f"\${total_capex:,.0f}"],
            ["Peak Working Capital (Y3 Ending NWC)", f"\${res_df['Y3 End NWC (\$)'].sum():,.0f}"],
            ["Avg. CIF Export Selling Price (\$/L)", f"\${avg_export_price:.2f} / L"],
            ["CIF COGS (\$/L)", f"\${eff_cogs_val:.2f} / L"],
            ["Steady-State Annual Volume", f"{res_df['Steady Vol (L)'].sum():,.0f} L"],
            ["Break-Even Volume & Revenue", f"{port_be_vol:,.0f} L (\${port_be_rev:,.0f})"],
            ["Payback Period (from Year 0)", f"{port_payback} Years" if port_payback else "> 3.0 Years"],
            ["Net Present Value (NPV)", f"\${port_npv:,.0f}"],
            ["Internal Rate of Return (IRR)", f"{port_irr*100:.1f}%" if not np.isnan(port_irr) else "N/A"],
            ["Relative Market Share %", f"{weighted_rel_share:.1f}%"],
            ["Real Market Growth %", f"{weighted_real_growth:.1f}%"],
            ["Net Margin % (3-Yr Avg)", f"{port_net_margin:.1f}%"],
            ["GPM Go / No-Go Recommendation", "✅ GO (Meets IRR & Payback)" if is_go else "⚠️ CONDITIONAL / REVIEW"]
        ], columns=["GPM Summary Parameter", "Project Value"])
        st.dataframe(summary_card, width="stretch", hide_index=True)

    with col_right:
        st.subheader("3-Year Consolidated Cash Flow & Cumulative Recovery")
        periods = ["Year 0 (CapEx)", "Year 1", "Year 2", "Year 3"]
        cum_cfs = np.cumsum(portfolio_cfs)
        fig_cf = go.Figure()
        fig_cf.add_trace(go.Bar(
            x=periods, y=portfolio_cfs, name="Annual Net Free Cash Flow (\$)",
            marker_color=["#1565C0" if v < 0 else "#2E7D32" for v in portfolio_cfs]
        ))
        fig_cf.add_trace(go.Scatter(
            x=periods, y=cum_cfs, name="Cumulative Cash Flow (\$)",
            mode="lines+markers", line=dict(color="#0D47A1", width=3)
        ))
        fig_cf.update_layout(
            height=300, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(255,255,255,0.8)",
            margin=dict(l=10, r=10, t=20, b=10), legend=dict(orientation="h", y=1.12)
        )
        st.plotly_chart(fig_cf, width="stretch")

        st.subheader("🏆 Top 5 Markets by NPV (\$)")
        top5_npv = res_df.sort_values(by="Country NPV (\$)", ascending=False).head(5)[
            ["Country", "Entry Wave", "Country NPV (\$)", "Country IRR (%)", "Payback Period (Yrs)"]
        ]
        st.dataframe(top5_npv, width="stretch", hide_index=True)

    st.divider()
    rank_c1, rank_c2 = st.columns(2)
    with rank_c1:
        st.subheader("⚡ Top 5 Markets with Shortest Payback")
        top5_pb = res_df.sort_values(by=["Payback_Num", "Country IRR (%)"], ascending=[True, False]).head(5)[
            ["Country", "Entry Wave", "Payback Period (Yrs)", "Break-Even Period (Yrs)", "Country IRR (%)", "Payment Profile"]
        ]
        st.dataframe(top5_pb, width="stretch", hide_index=True)

    with rank_c2:
        st.subheader("💰 Top 5 Markets with Lowest Investment Cost")
        top5_low_capex = res_df.sort_values(by=["Reg CapEx (\$)", "Country NPV (\$)"], ascending=[True, False]).head(5)[
            ["Country", "Entry Wave", "Reg CapEx (\$)", "Country NPV (\$)", "Country IRR (%)", "Payback Period (Yrs)"]
        ]
        st.dataframe(top5_low_capex, width="stretch", hide_index=True)

# ==============================================================================
# TAB 2: DETAILED COUNTRY CAPEX & MARKET ENTRY ANALYSIS
# ==============================================================================
with tab_capex:
    st.subheader("Part A: Country Market Entry, Distributor Pricing & 1st-Year Navagro Assumptions")
    edited_capex_mkt = st.data_editor(st.session_state.capex_mkt_df, num_rows="dynamic", width="stretch", height=320)
    if not edited_capex_mkt.equals(st.session_state.capex_mkt_df):
        st.session_state.capex_mkt_df = edited_capex_mkt
        st.rerun()

    st.divider()
    st.subheader("Part B: Itemized Reg & Trial CapEx Cost Schedule by Country ($)")
    edited_capex_cost = st.data_editor(st.session_state.capex_cost_df, num_rows="dynamic", width="stretch", height=320)
    if not edited_capex_cost.equals(st.session_state.capex_cost_df):
        st.session_state.capex_cost_df = edited_capex_cost
        st.rerun()

    cost_calc = edited_capex_cost.copy()
        cost_calc = edited_capex_cost.copy()
    cost_cols_numeric = [
        "Patent Search ($)", "GLP / Data Gen ($)", "Field Trials ($)",
        "Data Compensation ($)", "Govt Reg & Legalization ($)", "Other / Agent Costs ($)"
    ]
    cost_calc["Total Country CapEx ($)"] = cost_calc[cost_cols_numeric].sum(axis=1)

    capex_merged = pd.merge(edited_capex_mkt, cost_calc, on="Country", how="left").fillna(0)
    
    capex_out_rows = []
    eff_cogs_capex = cif_cogs * (1 + cogs_shock)

    for _, row in capex_merged.iterrows():
        dist_margin = float(row["Distributor Margin (%)"]) / 100.0
        curr_dist_p = float(row["Current Market Price @ Dist. (\$/L)"])
        curr_vol_k = float(row["Current Market Vol (000' Kg/Ltr)"])
        proj_dist_p = float(row["Projected Market Price @ Dist. (\$/L)"])
        proj_vol_k = float(row["Projected Market Vol (000' Kg/Ltr)"])
        comp_share_pct = float(row["Top Competitor Share (%)"])
        
        base_nav_p1 = cif_export_price if override_country_price else float(row["Navagro Price 1st Yr (\$/L)"])
        nav_p1 = base_nav_p1 * (1 + price_shock)
        
        nav_vol1_k = float(row["Navagro Vol 1st Yr (000' Kg/Ltr)"])
        c_wacc = float(row["WACC (%)"]) / 100.0
        tot_capex_c = float(row["Total Country CapEx (\$)"])

        implied_grower_p = curr_dist_p / (1 - dist_margin) if dist_margin < 1 else curr_dist_p
        curr_mkt_val_k = curr_dist_p * curr_vol_k
        proj_mkt_val_k = proj_dist_p * proj_vol_k
        
        nav_mkt_share_1st_yr = (nav_vol1_k / proj_vol_k * 100) if proj_vol_k > 0 else 0.0
        nav_rel_share_1st_yr = (nav_mkt_share_1st_yr / comp_share_pct * 100) if comp_share_pct > 0 else 0.0
        nav_rev_1st_yr_k = nav_p1 * nav_vol1_k
        nav_gm_1st_yr_pct = ((nav_p1 - eff_cogs_capex) / nav_p1 * 100) if nav_p1 > 0 else 0.0

        vol_y1 = nav_vol1_k * 1000.0
        vol_y2 = vol_y1 * (y2_ramp / y1_ramp) if y1_ramp > 0 else vol_y1 * 2.0
        vol_y3 = vol_y1 * (y3_ramp / y1_ramp) if y1_ramp > 0 else vol_y1 * 2.85
        
        c_flows = [-tot_capex_c]
        for vy in [vol_y1, vol_y2, vol_y3]:
            ebitda_c = vy * (nav_p1 * (1 - sga_pct) - eff_cogs_capex)
            c_flows.append(ebitda_c * (1 - tax_rate))

        c_npv_val = npf.npv(c_wacc, c_flows)
        c_irr_val = npf.irr(c_flows)
        c_pb_val = compute_payback(c_flows)

        capex_out_rows.append({
            "Country": row["Country"],
            "Wave": row["Wave"],
            "Price Yr -> Entry Yr": f"{int(row['Price Year'])} -> {int(row['Navagro Entry Year'])}",
            "Implied Grower Price (\$/L)": round(implied_grower_p, 2),
            "Curr. Mkt Value (000' $)": round(curr_mkt_val_k, 1),
            "Proj. Mkt Value (000' $)": round(proj_mkt_val_k, 1),
            "Navagro 1st Yr Price (\$/L)": round(nav_p1, 2),
            "Navagro 1st Yr Rev (000' $)": round(nav_rev_1st_yr_k, 1),
            "Navagro 1st Yr Share (%)": round(nav_mkt_share_1st_yr, 2),
            "Navagro Rel. Market Share % (1st Yr)": round(nav_rel_share_1st_yr, 1),
            "Navagro 1st Yr GM (%)": round(nav_gm_1st_yr_pct, 1),
            "WACC (%)": round(c_wacc * 100, 1),
            "Total Reg & Trial CapEx (\$)": round(tot_capex_c, 0),
            "Country NPV @ WACC (\$)": round(c_npv_val, 0),
            "Country IRR (%)": round(c_irr_val * 100, 1) if (c_irr_val is not None and not np.isnan(c_irr_val)) else 0.0,
            "Payback (Yrs)": c_pb_val if c_pb_val else "> 3.0"
        })

    capex_summary_df = pd.DataFrame(capex_out_rows)

    st.divider()
    st.subheader("Part C: Calculated Country CapEx Approval & Market Valuation Output")
    k_c1, k_c2, k_c3, k_c4 = st.columns(4)
    k_c1.metric("Projected Addressable Market (000' $)", f"${capex_summary_df['Proj. Mkt Value (000\' $)'].sum():,.0f}K")
    k_c2.metric("Navagro Year 1 Revenue (000' $)", f"${capex_summary_df['Navagro 1st Yr Rev (000\' $)'].sum():,.0f}K")
    k_c3.metric("Total Country Reg & Trial CapEx", f"${capex_summary_df['Total Reg & Trial CapEx (\$)'].sum():,.0f}")
    k_c4.metric("Total CapEx Schedule NPV", f"${capex_summary_df['Country NPV @ WACC (\$)'].sum():,.0f}")

    st.dataframe(capex_summary_df, width="stretch", hide_index=True)

    capex_buf = io.BytesIO()
    with pd.ExcelWriter(capex_buf, engine="openpyxl") as writer:
        edited_capex_mkt.to_excel(writer, sheet_name="Market_Pricing_Inputs", index=False)
        edited_capex_cost.to_excel(writer, sheet_name="Reg_Trial_CapEx_Costs", index=False)
        capex_summary_df.to_excel(writer, sheet_name="CapEx_Approval_Summary", index=False)
    st.download_button(
        label="📥 Download Detailed Country CapEx Sheet (.xlsx)",
        data=capex_buf.getvalue(),
        file_name="Navagro_Country_CapEx_Approval_Model.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

# ==============================================================================
# TAB 3: GLOBAL COMMERCIAL & NWC MODEL
# ==============================================================================
with tab_data:
    st.subheader("Editable Country Commercial & Working Capital Inputs")
    edited_df = st.data_editor(st.session_state.country_df, num_rows="dynamic", width="stretch", height=340)
    if not edited_df.equals(st.session_state.country_df):
        st.session_state.country_df = edited_df
        st.rerun()

    st.subheader("Country-Wise Profitability, IRR, Payback, Break-Even & NWC Schedule")
    display_res_df = res_df.drop(columns=["Payback_Num"])
    st.dataframe(display_res_df, width="stretch")

    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        summary_card.to_excel(writer, sheet_name="Executive_Summary", index=False)
        edited_df.to_excel(writer, sheet_name="Country_Inputs", index=False)
        display_res_df.to_excel(writer, sheet_name="Country_Outputs", index=False)
        capex_summary_df.to_excel(writer, sheet_name="CapEx_Details", index=False)
    st.download_button(
        label="📥 Download Complete GPM Model & Dashboard (.xlsx)",
        data=buffer.getvalue(),
        file_name="GPM_Global_Launch_Analysis.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

# ==============================================================================
# TAB 4: SENSITIVITY & WAVE ROLLUP
# ==============================================================================
with tab_sens:
    st.subheader("1. Launch Wave Rollup (NPV, IRR, NWC & Net Cash Flow)")
    wave_rows = []
    for wave_name, grp in res_df.groupby("Entry Wave"):
        w_cf0 = -grp["Reg CapEx ($)"].sum()
        w_cfs = [w_cf0, grp["Y1 Net CF ($)"].sum(), grp["Y2 Net CF ($)"].sum(), grp["Y3 Net CF ($)"].sum()]
        w_irr = npf.irr(w_cfs)
        w_pb = compute_payback(w_cfs)
        wave_rows.append({
            "Entry Wave": wave_name,
            "Markets": len(grp),
            "Steady Vol (L)": grp["Steady Vol (L)"].sum(),
            "Steady Rev ($)": grp["Steady Rev ($)"].sum(),
            "Reg CapEx ($)": grp["Reg CapEx ($)"].sum(),
            "Y3 End NWC ($)": grp["Y3 End NWC ($)"].sum(),
            "3-Yr Cum. Net CF ($)": sum(w_cfs),
            "Wave NPV ($)": round(npf.npv(wacc, w_cfs), 0),
            "Wave IRR (%)": round(w_irr * 100, 1) if (w_irr is not None and not np.isnan(w_irr)) else 0.0,
            "Wave Payback (Yrs)": w_pb if w_pb else "> 3.0"
        })
    wave_summary = pd.DataFrame(wave_rows)
    st.dataframe(wave_summary, width="stretch", hide_index=True)

    fig_bubble = px.scatter(
        res_df, x="Reg CapEx ($)", y="Country NPV ($)", size="Steady Rev ($)",
        color="Entry Wave", hover_name="Country",
        color_discrete_sequence=["#1B5E20", "#0D47A1", "#2E7D32", "#1976D2"],
        title="Country Portfolio Matrix: NPV ($) vs. Regulatory CapEx ($)"
    )
    st.plotly_chart(fig_bubble, width="stretch")

    st.divider()
    st.subheader("2. Two-Way Sensitivity Matrix: Global NPV ($) & IRR vs. Market Share & CIF COGS")
    shares_grid = [0.01, 0.015, 0.02, 0.03, 0.04]
    cogs_grid = [cif_cogs * 0.85, cif_cogs * 0.925, cif_cogs, cif_cogs * 1.075, cif_cogs * 1.15]
    
    sens_matrix = []
    for sh in shares_grid:
        row_dict = {"Target Share": f"{sh*100:.1f}%"}
        for cg in cogs_grid:
            sim_cf0 = -(st.session_state.country_df["Reg & Trial CapEx ($)"].sum() + glp_global_cost)
            sim_cfs = [sim_cf0, 0.0, 0.0, 0.0]
            for _, r in st.session_state.country_df.iterrows():
                vol = float(r["Total Crop Area (Ha)"]) * sh * dose_rate
                pr = cif_export_price if override_country_price else float(r["CIF Export Price ($/L)"])
                rg = float(r.get("Real Market Growth", 0.04))
                dso, dio, dpo = float(r["DSO (Days)"]), float(r["DIO (Days)"]), float(r["DPO (Days)"])
                p_nwc = 0.0
                for idx, rf in enumerate([y1_ramp, y2_ramp * (1 + rg), y3_ramp * ((1 + rg) ** 2)]):
                    vy = vol * rf
                    ry = vy * pr
                    cy = vy * cg
                    eb = ry - cy - (ry * sga_pct)
                    enwc = (ry * dso / 365.0) + (cy * dio / 365.0) - (cy * dpo / 365.0)
                    fc = max(0.0, (p_nwc + enwc) / 2.0) * wc_apr
                    tx = max(0.0, eb - fc) * tax_rate
                    sim_cfs[idx + 1] += (eb - fc - tx - (enwc - p_nwc))
                    p_nwc = enwc
            s_npv = npf.npv(wacc, sim_cfs)
            s_irr = npf.irr(sim_cfs)
            irr_str = f"{s_irr*100:.0f}%" if (s_irr is not None and not np.isnan(s_irr)) else "N/A"
            row_dict[f"COGS ${cg:.1f}/L"] = f"${s_npv:,.0f} ({irr_str})"
        sens_matrix.append(row_dict)
    st.table(pd.DataFrame(sens_matrix))

# ==============================================================================
# TAB 5: GLP ROADMAP & GPM STAGE-GATE SCORECARD
# ==============================================================================
with tab_glp:
    st.subheader("GPM Stage-Gate & CapEx Approval Check")
    g1, g2, g3, g4 = st.columns(4)
    g1.info(f"**3-Year Payback Rule:** {'✅ PASS' if (port_payback and port_payback <= 3.0) else '⚠️ REVIEW'} ({port_payback or '>3.0'} Yrs)")
    g2.info(f"**25% EBITDA Benchmark:** {'✅ PASS' if port_ebitda_margin >= 25.0 else '⚠️ BELOW'} ({port_ebitda_margin:.1f}%)")
    g3.info(f"**IRR vs WACC Hurdle:** {'✅ PASS' if (not np.isnan(port_irr) and port_irr > wacc) else '❌ BELOW'} ({port_irr*100:.1f}%)")
    g4.info(f"**Value Creation (NPV):** {'✅ POSITIVE' if port_npv > 0 else '❌ NEGATIVE'}")

    st.write("**OECD-GLP Data Generation & Patent-Expiry Milestones (2026–2030)**")
    glp_data = pd.DataFrame([
        ["Phase 1 (Dec 2026 – Feb 2027)", "Batch Production & GLP Kickoff", "Produce 5 pilot batches in India; start Phys-Chem, 6-Pack Tox & Accelerated Stability", "Sign Chinese TC supply + LoA for FPB & Cyhalofop 5-Batch GLP"],
        ["Phase 2 (Mar 2027 – Jul 2027)", "Core GLP & Indian CFS", "Complete 6-Pack Tox & Phys-Chem; obtain CIB&RC Export Reg + Apostilled CFS", "Complete Ecotox GLP; compile CAN Res. 2075 dossiers; legalize LoAs"],
        ["Phase 3 (Aug 2027 – Feb 2028)", "Wave 1 Filings & Wave 2 Trials", "Submit dossiers in Guyana, DR, Nigeria, CSP Sahel, Tanzania, Cambodia", "Execute 2-season trials in Colombia (ICA) & Peru (SENASA)"],
        ["Phase 4 (Mar 2028 – Sep 2028)", "Wave 1 Launch & Wave 2 Filing", "Commercial launch in Wave 1/1B; generate early cash flow to self-fund Wave 2", "Submit Wave 2 dossiers 18–24 months ahead of Q4 2029/Q1 2030 patent expiry"],
        ["Phase 5 (Q3 2029 – Q1 2030)", "Patent Cliff Day-1 Launch", "Shift Wave 1 supply to direct China toll-formulation via site-addition", "Obtain Andean approvals; pre-position inventory for Day-1 patent expiry launch"]
    ], columns=["Window", "Milestone", "Wave 1 / 1B Action", "Wave 2 (Andean) Action"])
    st.table(glp_data)

# ==============================================================================
# TAB 6: GEMINI AI EXECUTIVE STRATEGIST
# ==============================================================================
with tab_ai:
    st.subheader("AI-Powered Commercial, Credit & CapEx Approval Strategist")
    if st.button("🚀 Generate GPM Executive Briefing & Risk Prediction"):
        clean_key = api_key.strip().strip('"').strip("'")
        if not clean_key:
            st.warning("Please paste your Gemini API Key (starts with AQ. or AIza) in the left sidebar first.")
        else:
            with st.spinner("Analyzing IRR, Payback, Country CapEx, Relative Market Share & Working Capital Traps..."):
                try:
                    client = genai.Client(api_key=clean_key)
                    prompt_lines = [
                        f"Act as a Global Agrochemical Commercial Finance & GPM Director at Navagro.",
                        f"Analyze this product launch ({product_name}):",
                        f"- Executive Metrics: NPV ${port_npv:,.0f}, IRR {port_irr*100:.1f}%, Payback {port_payback} Yrs, Break-Even Vol {port_be_vol:,.0f} L, Avg CIF Export Price ${avg_export_price:.2f}/L, Relative Market Share {weighted_rel_share:.1f}%, Real Market Growth {weighted_real_growth:.1f}%, Net Margin {port_net_margin:.1f}%.",
                        f"- Wave Summary: {wave_summary.to_dict(orient='records')}",
                        f"- Fastest Payback Markets: {top5_pb.to_dict(orient='records')}",
                        f"- Lowest Investment Cost Markets: {top5_low_capex.to_dict(orient='records')}",
                        f"- Detailed Country CapEx & 1st Year Entry Analysis: {capex_summary_df.to_dict(orient='records')}",
                        "Provide a sharp executive memo covering:",
                        "1. Quick-Win Markets (Shortest Payback & Lowest CapEx): Highlight how fast-payback and low-CapEx bridged markets can be launched first to generate early cash flow.",
                        "2. GPM Portfolio & CIF Export Pricing Assessment: Evaluate our CIF Export Price vs. Distributor Margin assumptions and Navagro 1st-Year Relative Market Share across countries.",
                        "3. Country CapEx, Payback & Credit Traps: Flag countries where Payback exceeds 3.0 years or where heavy field trial CapEx + 120-180 day DSO erodes IRR, and recommend specific credit/bridging fixes.",
                        "4. Final Go / No-Go & Approval Recommendation: Clear sign-off guidance for Sales & Marketing, CFO, R&D, and GPM."
                    ]
                    prompt = "\n".join(prompt_lines)
                    response = None
                    last_err = None
                    for model_name in ["gemini-3.8-flash", "gemini-3.8-pro"]:
                        try:
                            response = client.models.generate_content(
                                model=model_name,
                                contents=prompt
                            )
                            break
                        except Exception as m_err:
                            last_err = m_err
                    if response:
                        st.markdown(response.text)
                    else:
                        st.error(f"Gemini API Error: {last_err}")
                except Exception as e:
                    st.error(f"Connection Error: {e}")
