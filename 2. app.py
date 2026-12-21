# ==============================================================================
# TAB 5: GEMINI AI EXECUTIVE STRATEGIST
# ==============================================================================
with tab_ai:
    st.subheader("AI-Powered Commercial, Credit & Market Share Predictor")
    if st.button("🚀 Generate GPM Executive Briefing & Risk Prediction"):
        clean_key = api_key.strip().strip('"').strip("'")
        if not clean_key:
            st.warning("Please paste your Gemini API Key (starts with AQ. or AIza) in the left sidebar first.")
        else:
            with st.spinner("Analyzing IRR, Payback, Relative Market Share, and Working Capital Traps..."):
                try:
                    client = genai.Client(api_key=clean_key)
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
                    response = None
                    last_err = None
                    for model_name in ["gemini-2.5-flash", "gemini-3-flash-preview", "gemini-2.0-flash"]:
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
