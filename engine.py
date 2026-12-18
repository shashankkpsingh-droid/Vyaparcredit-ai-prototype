# engine.py — Deterministic Verification & Fraud Graph Engine for VyaparCredit AI
import networkx as nx


def run_math_assertion(scenario: dict) -> dict:
    """Strictly verifies Opening + Credits - Debits == Stated Closing Balance."""
    opening = scenario["opening_balance"]
    stated_closing = scenario["closing_balance_stated"]

    total_credits = sum(
        tx["Amount"] for tx in scenario["bank_transactions"] if tx["Type"] == "Credit"
    )
    total_debits = sum(
        tx["Amount"] for tx in scenario["bank_transactions"] if tx["Type"] == "Debit"
    )

    computed_closing = opening + total_credits - total_debits
    variance = stated_closing - computed_closing
    passed = variance == 0

    return {
        "opening_balance": opening,
        "total_credits": total_credits,
        "total_debits": total_debits,
        "computed_closing": computed_closing,
        "stated_closing": stated_closing,
        "variance": variance,
        "passed": passed,
    }


def reconcile_gstr_2b(scenario: dict) -> list[dict]:
    """Matches GSTR-2B supplier invoices against bank statement debit transactions."""
    debits = [
        tx for tx in scenario["bank_transactions"] if tx["Type"] == "Debit"
    ]
    results = []

    for inv in scenario["gstr_2b_invoices"]:
        supplier = inv["Supplier"]
        inv_amt = inv["Amount"]

        # Find matching debit by supplier name substring
        matched_tx = next(
            (tx for tx in debits if supplier.lower() in tx["Description"].lower()),
            None,
        )

        if matched_tx is None:
            status = "Unmatched — No Bank Debit Found"
            bank_amt = 0
            diff = inv_amt
        elif matched_tx["Amount"] == inv_amt:
            status = "Matched"
            bank_amt = matched_tx["Amount"]
            diff = 0
        else:
            status = "Amount Mismatch"
            bank_amt = matched_tx["Amount"]
            diff = inv_amt - bank_amt

        results.append({
            "Invoice No": inv["Invoice No"],
            "Supplier": supplier,
            "GSTR-2B Amount": inv_amt,
            "Bank Debit": bank_amt,
            "Variance": diff,
            "Status": status,
        })

    return results


def detect_fraud_cycles(scenario: dict) -> tuple[nx.DiGraph, list[list[str]]]:
    """Builds a directed transaction graph and flags any circular trading loops."""
    G = nx.DiGraph()
    for src, dst, amount in scenario["network_edges"]:
        G.add_edge(src, dst, weight=amount)

    cycles = list(nx.simple_cycles(G))
    return G, cycles


def generate_constrained_cam(
    scenario: dict,
    math_res: dict,
    recon_res: list[dict],
    cycles: list[list[str]],
) -> str:
    """Synthesizes a citation-backed Credit Appraisal Memo from verified Python outputs only."""
    mismatches = [r for r in recon_res if r["Status"] != "Matched"]
    math_tag = "PASS" if math_res["passed"] else f"FAIL (Variance: ₹{math_res['variance']:,})"
    gst_active = "active" in scenario["gstn_status"].lower()

    if not math_res["passed"] or len(cycles) > 0 or not gst_active:
        recommendation = "DECLINE / ESCALATE FOR MANUAL CREDIT REVIEW"
    elif mismatches:
        recommendation = "HOLD — RESOLVE GSTR-2B EXCEPTIONS"
    else:
        recommendation = "PROCEED TO SANCTION COMMITTEE (LOW RISK)"

    cam_lines = [
        f"**Applicant:** {scenario['applicant']} (`{scenario['gstin']}`)  ",
        f"**Requested Facility:** {scenario['loan_amount']}  ",
        f"**Preliminary Recommendation:** **{recommendation}**",
        "",
        "### 1. Deterministic Cash-Flow Verification",
        f"- **Opening Balance:** ₹{math_res['opening_balance']:,} `[SRC: Bank Statement]`",
        f"- **Total Credits:** ₹{math_res['total_credits']:,} | **Total Debits:** ₹{math_res['total_debits']:,} `[SRC: Python Aggregation]`",
        f"- **Computed vs. Stated Closing:** ₹{math_res['computed_closing']:,} vs. ₹{math_res['stated_closing']:,} — **{math_tag}** `[SRC: Deterministic Assertion]`",
        "",
        "### 2. GSTN & GSTR-2B Reconciliation",
        f"- **GSTN Status:** {scenario['gstn_status']} ({scenario['gstn_filings_12m']}) `[SRC: Mock GSTN API]`",
        f"- **Invoice Exceptions:** {len(mismatches)} of {len(recon_res)} invoices flagged `[SRC: GSTR-2B Rec]`",
    ]

    for m in mismatches:
        cam_lines.append(
            f"  - *{m['Invoice No']} ({m['Supplier']}):* {m['Status']} (GSTR: ₹{m['GSTR-2B Amount']:,} vs. Bank: ₹{m['Bank Debit']:,})"
        )

    cam_lines.extend([
        "",
        "### 3. Network Fraud Ring Screening",
    ])

    if cycles:
        for idx, cycle in enumerate(cycles, 1):
            loop_str = " → ".join(cycle + [cycle[0]])
            cam_lines.append(
                f"- **ALERT — Circular Trading Loop #{idx}:** `{loop_str}` `[SRC: NetworkX Cycle Detection]`"
            )
    else:
        cam_lines.append(
            "- **No circular trading loops detected** across verified counterparty edges. `[SRC: NetworkX Cycle Detection]`"
        )

    return "\n".join(cam_lines)