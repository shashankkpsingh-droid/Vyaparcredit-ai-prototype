# VyaparCredit AI

An interactive prototype for an MSME cash-flow underwriting co-pilot built for Tier-2/3 NBFCs in India.

**Live Demo:** [Open Prototype](https://vyaparcredit-ai-prototype.streamlit.app/)

**Case Studies:** [Product Requirements Document](https://steady-fall-886.notion.site/VyaparCredit-AI-Product-Requirements-Document-PRD-410be2a3d8208066be48de5d3cb9f791?pvs=74) | [Lean Six Sigma A3 One-Pager](https://steady-fall-886.notion.site/Six-Sigma-A3-Case-Study-MSME-Underwriting-Process-Redesign-426be2a3d820806a8906d34370f3d029?pvs=74)

---

### Why I Built This
LLMs often make mistakes in arithmetic and lack audit trails. This prototype uses a **hybrid approach**:
* **Python** handles every math check, invoice match, and fraud graph calculation.
* **Memo synthesis** only uses those verified outputs—ensuring **0% math errors**.

---

### Try the 3 Sample Loan Files
Open the live demo and click any option at the top (no uploads needed):

* **Clean Approval (Low Risk)**  
  Balances reconcile with ₹0 variance, all invoices match, and no fraud loops exist.

* **Math & GSTR-2B Mismatch (Flagged)**  
  Catches an ₹85,000 closing-balance error, a mismatched invoice amount, and an unmatched supplier bill.

* **Circular Trading Fraud Ring (High Risk)**  
  Flags an `A → B → C → A` transaction loop and highlights the suspicious edges in red.

---

### Files in This Repo
* `data.py` — Sample MSME loan data (bank statements, GSTR-2B invoices, mock GSTN status).
* `engine.py` — Pure Python logic for math assertions, invoice matching, fraud detection, and memo generation.
* `app.py` — Split-screen Streamlit UI for reviewing tables, graphs, and the final credit memo.

---

### Target Impact (From Case Study)
* **Turnaround Time:** 72h → 18h
* **First-Pass Yield:** ~72% → 94%
* **Math Errors:** 0%

*Note: This is a portfolio prototype using synthetic data and mocked APIs. It does not connect to live banking or GSTN systems.*
