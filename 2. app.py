import io
import streamlit as st
import pandas as pd
import numpy as np
import numpy_financial as npf
from google import genai

st.set_page_config(page_title="Global Product Launch & GPM Analyzer", layout="wide")
st.title("🌾 Global Product Launch: GPM Executive Dashboard & AI Analyzer")
st.caption("Global Product Management (GPM) Decision Tool | NPV, IRR, Payback, Break-Even, Relative Market Share & NWC Modeling")

# --- DEFAULT DATA (INCLUDING COMPETITOR SHARE & REAL MARKET GROWTH FROM GPM SUMMARY) ---
# Columns: Wave, Region, Country, Reg Authority, Dossier, Total Area (Ha), Target Share,
# Leading Competitor Share, Real Market Growth %, FOB Price ($/L), Reg CapEx ($), Payment Profile, DSO, DIO, DPO
DEFAULT_COUNTRIES = [
    ["Wave 1", "Caribbean & Guianas", "Guyana", "PTCCB", "Formulated GLP + CFS", 185000, 0.02, 0.15, 0.04, 42.0, 18000, "Miller / Trade Credit (90d)", 90, 60, 30],
    ["Wave 1", "Caribbean & Guianas", "Suriname", "Min. Agric. (LVV)", "Formulated GLP + CFS", 65000, 0.02, 0.15, 0.03, 42.0, 15000, "Miller / Trade Credit (90d)", 90, 60, 30],
    ["Wave 1", "Caribbean & Guianas", "Dominican Republic", "Min. Agricultura", "Formulated GLP + CFS", 180000, 0.02, 0.18, 0.04, 44.0, 25000, "LATAM Crop Credit (120d)", 120, 60, 30],
    ["Wave 1", "Caribbean & Guianas", "Trinidad, Jamaica & Belize", "National PCBs", "Formulated GLP + CFS", 35000, 0.02, 0.20, 0.02, 40.0, 18000, "Standard Trade (60d)", 60, 60, 30],
    ["Wave 1", "West Africa (ECOWAS)", "Nigeria", "NAFDAC", "Formulated GLP + CFS", 4500000, 0.02, 0.12, 0.07, 28.0, 30000, "Advance / Confirmed LC (0d)", 0, 75, 30],
    ["Wave 1", "West Africa (ECOWAS)", "Ghana", "EPA Ghana", "Formulated GLP + CFS", 350000, 0.02, 0.14, 0.06, 28.0, 22000, "Sight LC / Short Credit (30d)", 30, 60, 30],
    ["Wave 1", "West Africa (ECOWAS)", "Sahelian States (CSP)", "CSP Committee", "Formulated GLP + CFS", 3650000, 0.02, 0.12, 0.06, 27.5, 45000, "Sight LC / Short Credit (30d)", 30, 75, 30],
    ["Wave 1", "East & Southern Africa", "Tanzania", "TPHPA", "Formulated GLP + CFS", 1100000, 0.02, 0.15, 0.06, 28.0, 25000, "Sight LC / Short Credit (30d)", 30, 60, 30],
    ["Wave 1", "East & Southern Africa", "Madagascar", "Min. Agric.", "Formulated GLP + CFS", 1500000, 0.02, 0.16, 0.05, 27.5, 22000, "Advance / Sight LC (0d)", 0, 75, 30],
    ["Wave 1", "East & Southern Africa", "Uganda & Mozambique", "National Authorities", "Formulated GLP + CFS", 300000, 0.02, 0.15, 0.05, 28.0, 20000, "Sight LC / Short Credit (30d)", 30, 60, 30],
    ["Wave 1", "Middle East & Central Asia", "Iraq", "Min. of Agriculture", "Formulated GLP + CFS", 90000, 0.02, 0.22, 0.03, 36.0, 25000, "Tender LC / Advance (0d)", 0, 60, 30],
    ["Wave 1", "Middle East & Central Asia", "Uzbekistan & Kazakhstan", "State Chem. Comm.", "Formulated GLP + CFS", 110000, 0.02, 0.20, 0.04, 35.0, 28000, "Advance / Sight LC (15d)", 15, 60, 30],
    ["Wave 1", "Middle East & Central Asia", "Egypt", "APC", "Formulated GLP + CFS", 450000, 0.02, 0.18, 0.04, 34.0, 30000, "LC 60 Days", 60, 60, 30],
    ["Wave 1B", "Central America", "Panama", "MIDA", "Formulated GLP + TC COA", 85000, 0.02, 0.20, 0.03, 42.0, 22000, "LATAM Crop Credit (120d)", 120, 60, 30],
    ["Wave 1B", "Central America", "Nicaragua", "IPSA", "Formulated + Basic TC", 95000, 0.02, 0.18, 0.04, 41.0, 20000, "LATAM Crop Credit (120d)", 120, 60, 30],
    ["Wave 1B", "Central America", "Honduras & El Salvador", "SENASA / MAG", "Formulated + Basic TC", 40000, 0.02, 0.18, 0.04, 41.0, 22000, "LATAM Crop Credit (120d)", 120, 60, 30],
    ["Wave 1B", "Southeast Asia (Frontier)", "Myanmar", "PPD", "Formulated GLP + CFS", 7000000, 0.02, 0.14, 0.05, 26.0, 25000, "Border TT / Advance (0d)", 0, 60, 30],
    ["Wave 1B", "Southeast Asia (Frontier)", "Cambodia", "MAFF", "Formulated GLP + CFS", 3400000, 0.02, 0.15, 0.06, 26.5, 25000, "Short Trade Credit (30d)", 30, 60, 30],
    ["Wave 1B", "Southeast Asia (Frontier)", "Laos", "DOA", "Formulated GLP + CFS", 800000, 0.02, 0.15, 0.05, 26.5, 18000, "Short Trade Credit (30d)", 30, 60, 30],
    ["Wave 2", "Andean + Venezuela", "Colombia", "ICA / ANLA / INS", "Mandatory 2x TC 5-Batch", 627000, 0.02, 0.22, 0.04, 45.0, 65000, "LATAM Crop Credit (150d)", 150, 75, 30],
    ["Wave 2", "Andean + Venezuela", "Peru", "SENASA / DIGESA", "Mandatory 2x TC 5-Batch", 438000, 0.02, 0.20, 0.04, 45.0, 60000, "LATAM Crop Credit (150d)", 150, 75, 30],
    ["Wave 2", "Andean + Venezuela", "Ecuador", "AGROCALIDAD", "Mandatory 2x TC 5-Batch", 350000, 0.02, 0.18, 0.04, 44.0, 55000, "LATAM Crop Credit (120d)", 120, 60, 30],
    ["Wave 2", "Andean + Venezuela", "Venezuela", "INSAI", "Mandatory TC 5-Batch", 135000, 0.02, 0.16, 0.03, 44.0, 35000, "USD / USDT Advance (0d)", 0, 60, 30],
    ["Wave 3", "Tier-2 Giants (Hold)", "Brazil", "MAPA / IBAMA / ANVISA", "Full Tier-2 TC + Local Tox", 1600000, 0.02, 0.25, 0.05, 32.0, 250000, "Safra Crop Credit (180d)", 180, 90, 30],
    ["Wave 3", "Tier-2 Giants (Hold)", "Vietnam", "PPD", "Full Tier-2 TC + IP Hold", 7100000, 0.02, 0.16, 0.04, 29.0, 90000, "Distributor Credit (60d)", 60, 60, 30],
    ["Wave 3", "Tier-2 Giants (Hold)", "Indonesia", "Kementan", "Full Tier-2 TC + IP Hold", 10200000, 0.02, 0.18, 0.04, 30.0, 95000, "Distributor Credit (60d)", 60, 60, 30],
    ["Wave 3", "Tier-2 Giants (Hold)", "Thailand", "DOA", "Full Tier-2 TC + IP Hold", 9500000, 0.02, 0.16, 0.03, 29.0, 90000, "Distributor Credit (60d)", 60, 60, 30],
    ["Wave 3", "Tier-2 Giants (Hold)", "Philippines", "FPA", "Full Tier-2 TC + IP Hold", 4800000, 0.02, 0.18, 0.04, 43.0, 80000, "Distributor Credit (60d)", 60, 60, 30],
]

COLUMNS = [
    "Entry Wave", "Region", "Country / Territory", "Regulatory Authority",
    "Dossier Requirement", "Total Crop Area (Ha)", "Target Share",
    "Top Competitor Share", "Real Market Growth", "FOB Price ($/L)",
    "Reg & Trial CapEx ($)", "Payment Profile", "DSO (Days)", "DIO (Days)", "DPO (Days)"
]

# --- HELPER FUNCTION: EXACT PAYBACK PERIOD IN YEARS ---
def compute_payback(cash_flows):
    cum_cf = 0.0
    for year_idx, cf in enumerate(cash_flows):
        prev_cum = cum_cf
        cum_cf += cf
        if year_idx > 0 and cum_cf >= 0:
            if cf > 0:
                return round((year_idx - 1) + abs(prev_cum) / cf, 2)
            return float(year_idx)
    return None  # Not paid back within projection horizon

# --- SIDEBAR: GLOBAL ASSUMPTIONS & EXCEL UPLOAD ---
with st.sidebar:
    st.header("1. AI & Product Metadata")
    api_key = st.text_input("Gemini API Key", type="password", help="Get free key at google.com")
    product_name = st.text_input("Molecule / Product", "Florpyrauxifen-Benzyl 2.13% + Cyhalofop-Butyl 10.64% EC")
    gpm_lead = st.text_input("GPM Project Owner", "Global Product Management")
    
    st.header("2. Formulation & Cost Inputs")
    cif_cogs = st.number_input("CIF COGS ($ / Liter)", value=19.0, step=0.5)
    dose_rate = st.number_input("Dose Rate (Liters / Ha)", value=1.1, step=0.1)
    ai1_gl = st.number_input("AI-1 Active Content (g/L)", value=25.0, step=1.0)
    ai2_gl = st.number_input("AI-2 Active Content (g/L)", value=125.0, step=5.0)
    sga_pct = st.slider("SG&A & Marketing (% Rev)", 0.0, 25.0, 8.0) / 100
    glp_global_cost = st.number_input("Central OECD-GLP Package ($)", value=15000, step=1000)

    st.header("3. Capital, Tax & Ramp-Up")
    wacc = st.slider("Discount Rate / WACC (%)", 5.0, 25.0, 12.0) / 100
    wc_apr = st.slider("Working Capital Financing APR (%)", 2.0, 20.0, 9.0) / 100
    tax_rate = st.slider("Effective Corporate Tax (%)", 0.0, 35.0, 0.0) / 100
    y1_ramp = st.slider("Year 1 Ramp (% Steady State)", 10, 100, 35) / 100
    y2_ramp = st.slider("Year 2 Ramp (% Steady State)", 20, 100, 70) / 100
    y3_ramp = st.slider("Year 3 Ramp (% Steady State)", 50, 150, 100) / 100

    st.header("4. Stress-Test Sliders")
    share_mult = st.slider("Market Share Multiplier (1.0x = Base)", 0.5, 2.5, 1.0, 0.25)
    price_shock = st.slider("FOB Selling Price Shock (%)", -25, 25, 0) / 100
    cogs_shock = st.slider("CIF COGS Shock (%)", -25, 25, 0) / 100

    st.header("5. Upload Custom Excel")
    uploaded_file = st.file_uploader("Upload Country Table (.xlsx)", type=["xlsx"])

# Load DataFrame
if uploaded_file is not None:
    try:
        raw_df = pd.read_excel(uploaded_file)
    except Exception as e:
        st.error(f"Could not read Excel file: {e}")
        raw_df = pd.DataFrame(DEFAULT_COUNTRIES, columns=COLUMNS)
else:
    raw_df = pd.DataFrame(DEFAULT_COUNTRIES, columns=COLUMNS)

# Initialize session state for edited table so Dashboard tab can read live edits
if "country_df" not in st.session_state or uploaded_file is not None:
    st.session_state.country_df = raw_df.copy()

# --- CORE CALCULATION FUNCTION ---
def run_financial_model(df_input):
    eff_cogs = cif_cogs * (1 + cogs_shock)
    calc_rows = []
    port_cf0 = -(df_input["Reg & Trial CapEx ($)"].sum() + glp_global_cost)
    port_cfs = [port_cf0, 0.0, 0.0, 0.0]

    for _, r in df_input.iterrows():
        area = float(r["Total Crop Area (Ha)"])
        share = float(r["Target Share"]) * share_mult
        comp_share = float(r.get("Top Competitor Share", 0.15))
        real_growth = float(r.get("Real Market Growth", 0.04))
        price = float(r["FOB Price ($/L)"]) * (1 + price_shock)
        capex = float(r["Reg & Trial CapEx ($)"])
        dso, dio, dpo = float(r["DSO (Days)"]), float(r["DIO (Days)"]), float(r["DPO (Days)"])

        # Relative Market Share % = Own Market Share / Largest Competitor's Market Share (GPM Formula)
        rel_mkt_share_pct = (share / comp_share * 100) if comp_share > 0 else 0.0

        treated_ha = area * share
        steady_vol = treated_ha * dose_rate
        total_mkt_vol = area * dose_rate
        total_mkt_size_usd = total_mkt_vol * price
        steady_rev = steady_vol * price

        ai1_tc_kg = (steady_vol * ai1_gl) / 1000.0
        ai2_tc_kg = (steady_vol * ai2_gl) / 1000.0
        gm_per_l = price - eff_cogs
        gm_pct = (gm_per_l / price * 100) if price > 0 else 0.0
        ccc = dso + dio - dpo

        # Break-Even Volume (Liters needed to cover Reg CapEx after variable & SG&A costs)
        contrib_after_sga = price * (1 - sga_pct) - eff_cogs
        be_vol = (capex / contrib_after_sga) if contrib_after_sga > 0 else np.nan
        be_rev = be_vol * price if not np.isnan(be_vol) else np.nan

        # 3-Year Ramp-Up, NWC & Free Cash Flow
        # Incorporate Real Market Growth in Years 2 and 3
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

        # Break-Even Period (Years to reach Break-Even Cumulative Volume)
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
            "Target Share (%)": round(share * 100, 2),
            "Rel. Market Share (%)": round(rel_mkt_share_pct, 1),
            "Real Growth (%)": round(real_growth * 100, 1),
            "Steady Vol (L)": round(steady_vol, 0),
            "Total Mkt Size ($)": round(total_mkt_size_usd, 0),
            "Steady Rev ($)": round(steady_rev, 0),
            "Net Margin (%)": round(net_margin_pct, 1),
            "Reg CapEx ($)": capex,
            "Break-Even Vol (L)": round(be_vol, 0) if not np.isnan(be_vol) else 0,
            "Break-Even Period (Yrs)": be_period_yrs if be_period_yrs is not None else "> 3.0",
            "Payback Period (Yrs)": c_payback if c_payback is not None else "> 3.0",
            "Y1 Net CF ($)": round(yr_cfs[1], 0),
            "Y2 Net CF ($)": round(yr_cfs[2], 0),
            "Y3 Net CF ($)": round(yr_cfs[3], 0),
            "Y3 End NWC ($)": round(yr_nwcs[2], 0),
            "3-Yr Fin. Cost ($)": round(sum(yr_fin_costs), 0),
            "3-Yr Cum. EBITDA ($)": round(sum(yr_ebitdas), 0),
            "3-Yr Cum. Net CF ($)": round(sum(yr_cfs), 0),
            "Country NPV ($)": round(c_npv, 0),
            "Country IRR (%)": round(c_irr * 100, 1) if (c_irr is not None and not np.isnan(c_irr)) else 0.0,
        })

    return pd.DataFrame(calc_rows), port_cfs

res_df, portfolio_cfs = run_financial_model(st.session_state.country_df)

# --- PORTFOLIO-LEVEL AGGREGATE METRICS ---
port_npv = npf.npv(wacc, portfolio_cfs)
port_irr = npf.irr(portfolio_cfs)
port_payback = compute_payback(portfolio_cfs)

total_capex = -portfolio_cfs[0]
total_mkt_size = res_df["Total Mkt Size ($)"].sum()
total_steady_rev = res_df["Steady Rev ($)"].sum()
avg_fob_price = (total_steady_rev / res_df["Steady Vol (L)"].sum()) if res_df["Steady Vol (L)"].sum() > 0 else 0
eff_cogs_val = cif_cogs * (1 + cogs_shock)
port_contrib_per_l = avg_fob_price * (1 - sga_pct) - eff_cogs_val
port_be_vol = (total_capex / port_contrib_per_l) if port_contrib_per_l > 0 else 0
port_be_rev = port_be_vol * avg_fob_price

# Weighted Relative Market Share & Real Growth
weighted_rel_share = (res_df["Rel. Market Share (%)"] * res_df["Steady Rev ($)"]).sum() / total_steady_rev if total_steady_rev > 0 else 0
weighted_real_growth = (res_df["Real Growth (%)"] * res_df["Total Mkt Size ($)"]).sum() / total_mkt_size if total_mkt_size > 0 else 0
total_3yr_ebitda = res_df["3-Yr Cum. EBITDA ($)"].sum()
total_3yr_fin_cost = res_df["3-Yr Fin. Cost ($)"].sum()
total_3yr_rev = res_df["Steady Rev ($)"].sum() * (y1_ramp + y2_ramp + y3_ramp)
port_net_margin = ((total_3yr_ebitda - total_3yr_fin_cost) / total_3yr_rev * 100) if total_3yr_rev > 0 else 0
port_ebitda_margin = (total_3yr_ebitda / total_3yr_rev * 100) if total_3yr_rev > 0 else 0

# --- NAVIGATION TABS (EXECUTIVE SUMMARY DASHBOARD FIRST) ---
tab_dash, tab_data, tab_sens, tab_glp, tab_ai = st.tabs([
    "📋 1. Executive Summary Dashboard",
    "🌍 2. Country-Wise Data & Cash Flows",
    "🎚️ 3. Sensitivity & Wave Analysis",
    "🧪 4. GLP Roadmap & GPM Gate",
    "🤖 5. Gemini AI Risk & Strategy"
])

# ==============================================================================
# TAB 1: EXECUTIVE SUMMARY DASHBOARD (MIRRORS YOUR GPM CAPEX SUMMARY FORM)
# ==============================================================================
with tab_dash:
    st.subheader(f"Executive Project Summary: {product_name}")
    
    # Row 1: Core Financial Returns (NPV, IRR, Payback, Break-Even)
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Project NPV (@ WACC)", f"${port_npv:,.0f}", delta="Value Accretive" if port_npv > 0 else "Negative NPV")
    m2.metric("Project IRR (%)", f"{port_irr*100:.1f}%" if not np.isnan(port_irr) else "N/A", delta=f"vs {wacc*100:.1f}% WACC")
    m3.metric("Payback Period", f"{port_payback} Yrs" if port_payback else "> 3.0 Yrs", delta="Target: <= 3.0 Yrs")
    m4.metric("Global Break-Even Volume", f"{port_be_vol:,.0f} L", delta=f"${port_be_rev:,.0f} Rev")

    # Row 2: Market & Margin Metrics (Relative Market Share, Real Growth, Net Margin, Total Market Size)
    m5, m6, m7, m8 = st.columns(4)
    m5.metric("Relative Market Share %", f"{weighted_rel_share:.1f}%", help="Our Market Share / Largest Competitor Share")
    m6.metric("Real Market Growth %", f"{weighted_real_growth:.1f}%", help="Weighted annual served market volume growth")
    m7.metric("Net Margin % (After NWC Int.)", f"{port_net_margin:.1f}%", delta=f"EBITDA: {port_ebitda_margin:.1f}%")
    m8.metric("Total Served Market Size", f"${total_mkt_size:,.0f}", delta=f"Steady Rev: ${total_steady_rev:,.0f}")

    st.divider()

    # Left: GPM CapEx Approval Summary Table | Right: Cash Flow & Country Top Performers
    col_left, col_right = st.columns([1.1, 1.2])

    with col_left:
        st.subheader("GPM CapEx & Commercial Summary Card")
        summary_card = pd.DataFrame([
            ["Product / Molecule", product_name],
            ["Total Investment (GLP + Reg. CapEx)", f"${total_capex:,.0f}"],
            ["Peak Working Capital (Y3 Ending NWC)", f"${res_df['Y3 End NWC ($)'].sum():,.0f}"],
            ["Avg. Selling Price (FOB $/L)", f"${avg_fob_price:.2f} / L"],
            ["Steady-State Annual Volume", f"{res_df['Steady Vol (L)'].sum():,.0f} L"],
            ["Break-Even Volume & Revenue", f"{port_be_vol:,.0f} L (${port_be_rev:,.0f})"],
            ["Payback Period (from Year 0)", f"{port_payback} Years" if port_payback else "> 3.0 Years"],
            ["Net Present Value (NPV)", f"${port_npv:,.0f}"],
            ["Internal Rate of Return (IRR)", f"{port_irr*100:.1f}%" if not np.isnan(port_irr) else "N/A"],
            ["Relative Market Share %", f"{weighted_rel_share:.1f}%"],
            ["Real Market Growth %", f"{weighted_real_growth:.1f}%"],
            ["Net Margin % (3-Yr Avg)", f"{port_net_margin:.1f}%"],
            ["GPM Go / No-Go Recommendation", "✅ GO (Meets IRR & Payback)" if (port_npv > 0 and (port_payback or 99) <= 3.0) else "⚠️ CONDITIONAL / REVIEW"]
        ], columns=["GPM Summary Parameter", "Project Value"])
        st.table(summary_card)

    with col_right:
        st.subheader("3-Year Consolidated Net Cash Flow ($)")
        cf_chart_df = pd.DataFrame({
            "Period": ["Year 0 (CapEx)", "Year 1", "Year 2", "Year 3"],
            "Net Free Cash Flow ($)": portfolio_cfs,
            "Cumulative Cash Flow ($)": np.cumsum(portfolio_cfs)
        })
        st.bar_chart(cf_chart_df.set_index("Period")[["Net Free Cash Flow ($)", "Cumulative Cash Flow ($)"]])

        st.subheader("Top 5 Markets by NPV ($)")
        top5 = res_df.sort_values(by="Country NPV ($)", ascending=False).head(5)[
            ["Country", "Entry Wave", "Country NPV ($)", "Country IRR (%)", "Payback Period (Yrs)", "Rel. Market Share (%)"]
        ]
        st.dataframe(top5, use_container_width=True, hide_index=True)

# ==============================================================================
# TAB 2: COUNTRY-WISE DATA ENTRY & FULL CALCULATIONS
# ==============================================================================
with tab_data:
    st.subheader("Editable Country Inputs (Double-Click Cells to Update Model Live)")
    edited_df = st.data_editor(st.session_state.country_df, num_rows="dynamic", use_container_width=True, height=340)
    if not edited_df.equals(st.session_state.country_df):
        st.session_state.country_df = edited_df
        st.rerun()

    st.subheader("Country-Wise Profitability, IRR, Payback, Break-Even & Market Share")
    st.dataframe(res_df, use_container_width=True)

    # Excel Download Button
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        summary_card.to_excel(writer, sheet_name="Executive_Summary", index=False)
        edited_df.to_excel(writer, sheet_name="Country_Inputs", index=False)
        res_df.to_excel(writer, sheet_name="Country_Outputs", index=False)
    st.download_button(
        label="📥 Download Complete GPM Model & Dashboard (.xlsx)",
        data=buffer.getvalue(),
        file_name="GPM_Global_Launch_Analysis.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

# ==============================================================================
# TAB 3: SENSITIVITY & WAVE ROLLUP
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
    st.dataframe(wave_summary, use_container_width=True, hide_index=True)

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
                pr = float(r["FOB Price ($/L)"])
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
# TAB 4: GLP ROADMAP & GPM STAGE-GATE SCORECARD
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
# TAB 5: GEMINI AI EXECUTIVE STRATEGIST
# ==============================================================================
with tab_ai:
    st.subheader("AI-Powered Commercial, Credit & Market Share Predictor")
    if st.button("🚀 Generate GPM Executive Briefing & Risk Prediction"):
        if not api_key:
            st.warning("Please paste your Gemini API Key in the left sidebar first.")
        else:
            with st.spinner("Analyzing IRR, Payback, Relative Market Share, and Working Capital Traps..."):
                client = genai.Client(api_key=api_key)
                prompt = f"""
                Act as a Global Agrochemical Commercial Finance & GPM Director.
                Analyze this product launch ({product_name}):
                - Executive Metrics: NPV ${port_npv:,.0f}, IRR {port_irr*100:.1f}%, Payback {port_payback} Yrs, Break-Even Vol {port_be_vol:,.0f} L, Relative Market Share {weighted_rel_share:.1f}%, Real Market Growth {weighted_real_growth:.1f}%, Net Margin {port_net_margin:.1f}%.
                - Wave Summary: {wave_summary.to_dict(orient='records')}
                - Country Performance: {res_df[['Country', 'Entry Wave', 'Rel. Market Share (%)', 'Real Growth (%)', 'Break-Even Period (Yrs)', 'Payback Period (Yrs)', 'Country NPV ($)', 'Country IRR (%)']].to_dict(orient='records')}

                Provide a sharp executive memo covering:
                1. **GPM Portfolio & Market Share Assessment:** Evaluate our Relative Market Share ({weighted_rel_share:.1f}%) and Real Market Growth ({weighted_real_growth:.1f}%)—where can we push premium pricing vs. where must we defend volume?
                2. **Payback, Break-Even & Credit Traps:** Flag countries where Payback exceeds 3.0 years or where 120–180 day DSO erodes IRR, and recommend specific credit/pricing fixes.
                3. **Final Go / No-Go & Approval Recommendation:** Clear sign-off guidance for Sales & Marketing, CFO, R&D, and GPM.
                """
                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=prompt
                )
                st.markdown(response.text)
