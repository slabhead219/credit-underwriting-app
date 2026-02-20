import streamlit as st
import pdfplumber
import pandas as pd
from openai import OpenAI

st.set_page_config(page_title="D2C Credit Underwriting Tool", layout="wide")

st.title("🇮🇳 Indian D2C Credit Underwriting Tool")

# -------------------------------
# File Upload Section
# -------------------------------
st.header("Upload Financial Documents")

uploaded_files = st.file_uploader(
    "Upload PDFs, CSVs, Excel files",
    accept_multiple_files=True
)

pdf_text = ""
dataframes = []

if uploaded_files:
    for file in uploaded_files:
        if file.name.endswith(".pdf"):
            with pdfplumber.open(file) as pdf:
                for page in pdf.pages:
                    pdf_text += page.extract_text() or ""
        elif file.name.endswith(".csv"):
            dataframes.append(pd.read_csv(file))
        elif file.name.endswith((".xlsx", ".xls")):
            dataframes.append(pd.read_excel(file))

# -------------------------------
# Manual Financial Inputs
# -------------------------------
st.header("Financial Inputs")

col1, col2 = st.columns(2)

with col1:
    revenue = st.number_input("Annual Revenue", min_value=0.0)
    ebitda = st.number_input("EBITDA", min_value=0.0)
    total_debt = st.number_input("Total Debt", min_value=0.0)
    interest = st.number_input("Annual Interest Payment", min_value=0.0)

with col2:
    current_assets = st.number_input("Current Assets", min_value=0.0)
    current_liabilities = st.number_input("Current Liabilities", min_value=0.0)
    cash_balance = st.number_input("Cash Balance", min_value=0.0)
    monthly_burn = st.number_input("Monthly Burn (0 if profitable)", min_value=0.0)

country_writeup = st.text_area("Business & Geography Writeup")

# -------------------------------
# Credit Analysis Button
# -------------------------------
if st.button("Run Credit Analysis"):

    # Calculate Ratios
    dscr = ebitda / interest if interest != 0 else 999
    current_ratio = current_assets / current_liabilities if current_liabilities != 0 else 999
    debt_to_ebitda = total_debt / ebitda if ebitda != 0 else 999
    runway = cash_balance / monthly_burn if monthly_burn != 0 else 999

    ratios = {
        "DSCR": round(dscr,2),
        "Current Ratio": round(current_ratio,2),
        "Debt/EBITDA": round(debt_to_ebitda,2),
        "Runway (Months)": round(runway,2)
    }

    st.subheader("Key Ratios")
    st.json(ratios)

    # Red Flags
    red_flags = []

    if dscr < 1.2:
        red_flags.append("Low DSCR – repayment risk")

    if current_ratio < 1:
        red_flags.append("Working capital stress")

    if debt_to_ebitda > 4:
        red_flags.append("High leverage")

    if runway < 6:
        red_flags.append("Low cash runway")

    if len(red_flags) == 0:
        red_flags.append("No major financial red flags detected")

    st.subheader("Red Flags")
    for flag in red_flags:
        st.warning(flag)

    # -------------------------------
    # AI Credit Memo
    # -------------------------------
    st.header("AI Credit Memo")

    api_key = st.text_input("Enter OpenAI API Key", type="password")

    if api_key:
        client = OpenAI(api_key=api_key)

        prompt = f"""
        Act like a senior credit analyst underwriting an Indian D2C startup.

        Financial Ratios:
        {ratios}

        Red Flags:
        {red_flags}

        Business Summary:
        {country_writeup}

        Financial Extract:
        {pdf_text[:4000]}

        Generate:
        1. Executive Summary
        2. Risk Analysis
        3. Suggested Debt Limit
        4. Tenure & Moratorium
        5. Covenants
        6. Approve / Conditional / Reject decision
        """

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3
        )

        st.success("Credit Memo Generated")
        st.write(response.choices[0].message.content)