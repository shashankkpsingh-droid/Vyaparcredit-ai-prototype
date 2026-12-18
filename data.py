# data.py — Synthetic "Golden Test Set" for VyaparCredit AI Prototype

SCENARIOS = {
    "Clean Approval (Low Risk)": {
        "applicant": "Shree Ganesh Textiles Pvt Ltd",
        "gstin": "27AABCS1429B1Z5",
        "loan_amount": "₹25,00,000",
        "gstn_status": "Active",
        "gstn_filings_12m": "12 / 12 On-Time",
        "opening_balance": 450000,
        "closing_balance_stated": 620000,
        "bank_transactions": [
            {"Date": "2026-10-02", "Description": "NEFT-Cotton Mills India", "Type": "Debit", "Amount": 180000},
            {"Date": "2026-10-08", "Description": "UPI-Metro Garments Receipt", "Type": "Credit", "Amount": 250000},
            {"Date": "2026-10-15", "Description": "NEFT-Apex Dyeing House", "Type": "Debit", "Amount": 90000},
            {"Date": "2026-10-22", "Description": "RTGS-Reliance Retail Order", "Type": "Credit", "Amount": 190000},
        ],
        "gstr_2b_invoices": [
            {"Invoice No": "CMI-104", "Supplier": "Cotton Mills India", "Amount": 180000},
            {"Invoice No": "ADH-211", "Supplier": "Apex Dyeing House", "Amount": 90000},
        ],
        "network_edges": [
            ("Shree Ganesh Textiles", "Cotton Mills India", 180000),
            ("Shree Ganesh Textiles", "Apex Dyeing House", 90000),
            ("Metro Garments", "Shree Ganesh Textiles", 250000),
            ("Reliance Retail", "Shree Ganesh Textiles", 190000),
        ],
    },
    "Math & GSTR-2B Mismatch (Flagged)": {
        "applicant": "Kaveri Hardware & Electricals",
        "gstin": "29AAACR5055K1Z7",
        "loan_amount": "₹15,00,000",
        "gstn_status": "Active",
        "gstn_filings_12m": "9 / 12 On-Time",
        "opening_balance": 200000,
        "closing_balance_stated": 395000,  # Deliberate error! True closing is 310,000
        "bank_transactions": [
            {"Date": "2026-10-03", "Description": "NEFT-Bharat Cables", "Type": "Debit", "Amount": 140000},
            {"Date": "2026-10-11", "Description": "IMPS-Sun Infra Projects", "Type": "Credit", "Amount": 300000},
            {"Date": "2026-10-19", "Description": "NEFT-Omega Switchgears", "Type": "Debit", "Amount": 50000},
        ],
        "gstr_2b_invoices": [
            {"Invoice No": "BC-889", "Supplier": "Bharat Cables", "Amount": 140000},
            {"Invoice No": "OS-412", "Supplier": "Omega Switchgears", "Amount": 120000},  # Mismatch vs bank debit (50k)
            {"Invoice No": "UT-901", "Supplier": "Unverified Traders", "Amount": 75000},   # No matching bank debit
        ],
        "network_edges": [
            ("Kaveri Hardware", "Bharat Cables", 140000),
            ("Kaveri Hardware", "Omega Switchgears", 50000),
            ("Sun Infra Projects", "Kaveri Hardware", 300000),
        ],
    },
    "Circular Trading Fraud Ring (High Risk)": {
        "applicant": "Apex Global Imports LLP",
        "gstin": "07AAACA1234F1Z2",
        "loan_amount": "₹50,00,000",
        "gstn_status": "Suspended (Review)",
        "gstn_filings_12m": "6 / 12 On-Time",
        "opening_balance": 100000,
        "closing_balance_stated": 100000,
        "bank_transactions": [
            {"Date": "2026-10-05", "Description": "RTGS-Nova Trading Co", "Type": "Debit", "Amount": 450000},
            {"Date": "2026-10-07", "Description": "RTGS-Zenith Logistics", "Type": "Credit", "Amount": 450000},
        ],
        "gstr_2b_invoices": [
            {"Invoice No": "NTC-501", "Supplier": "Nova Trading Co", "Amount": 450000},
        ],
        "network_edges": [
            ("Apex Global Imports", "Nova Trading Co", 450000),
            ("Nova Trading Co", "Zenith Logistics", 448000),
            ("Zenith Logistics", "Apex Global Imports", 450000),  # Circular loop: A -> B -> C -> A
        ],
    },
}