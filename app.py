# app.py — VyaparCredit AI Split-Screen Underwriter Prototype
import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd
import streamlit as st

from data import SCENARIOS
from engine import (
    detect_fraud_cycles,
    generate_constrained_cam,
    reconcile_gstr_2b,
    run_math_assertion,
)

st.set_page_config(
    page_title="VyaparCredit AI | Underwriting Prototype",
    layout="wide",
)

# --- Header ---
st.title("VyaparCredit AI — Hybrid Underwriting Prototype")
st.caption(
    "Mocked-API, real-logic demo: Deterministic Python math assertions + GSTR-2B reconciliation "
    "+ NetworkX circular trading detection + Constrained CAM synthesis."
)

# --- Top Control Bar: Zero-Friction Scenario Selector ---
selected_name = st.radio(
    "Select a synthetic MSME loan file to inspect:",
    list(SCENARIOS.keys()),
    horizontal=True,
)
scenario = SCENARIOS[selected_name]

# Run deterministic backend engine
math_res = run_math_assertion(scenario)
recon_res = reconcile_gstr_2b(scenario)
G, cycles = detect_fraud_cycles(scenario)
cam_markdown = generate_constrained_cam(scenario, math_res, recon_res, cycles)

# --- Top KPI Strip ---
mismatches_count = sum(1 for r in recon_res if r["Status"] != "Matched")
col_k1, col_k2, col_k3, col_k4 = st.columns(4)
col_k1.metric("Requested Loan", scenario["loan_amount"])
col_k2.metric(
    "Math Assertion",
    "PASS" if math_res["passed"] else "FAIL",
    delta=f"₹{math_res['variance']:,} variance" if not math_res["passed"] else "0 variance",
    delta_color="normal" if math_res["passed"] else "inverse",
)
col_k3.metric(
    "GSTR-2B Exceptions",
    f"{mismatches_count} / {len(recon_res)}",
    delta="Flagged" if mismatches_count > 0 else "All Matched",
    delta_color="inverse" if mismatches_count > 0 else "normal",
)
col_k4.metric(
    "Fraud Loops Detected",
    len(cycles),
    delta="High Risk" if cycles else "Clear",
    delta_color="inverse" if cycles else "normal",
)

st.divider()

# --- Split-Screen Underwriter Review UI ---
left_pane, right_pane = st.columns([1.1, 1.0], gap="large")

with left_pane:
    st.subheader("Source Data & Network Graph")

    with st.expander("Extracted Bank Statement", expanded=True):
        st.dataframe(pd.DataFrame(scenario["bank_transactions"]), use_container_width=True, hide_index=True)

    with st.expander("GSTR-2B Reconciliation Table", expanded=True):
        st.dataframe(pd.DataFrame(recon_res), use_container_width=True, hide_index=True)

    st.markdown("#### Counterparty Transaction Graph (`NetworkX`)")
    fig, ax = plt.subplots(figsize=(6.5, 4.0))
    pos = nx.spring_layout(G, seed=42)

    # Highlight cycle edges in red if fraud loop exists
    cycle_edges = set()
    for c in cycles:
        for i in range(len(c)):
            cycle_edges.add((c[i], c[(i + 1) % len(c)]))

    edge_colors = [
        "#d62728" if (u, v) in cycle_edges else "#4c78a8" for u, v in G.edges()
    ]
    nx.draw_networkx_nodes(G, pos, node_color="#e8f0fe", edgecolors="#1a73e8", node_size=1800, ax=ax)
    nx.draw_networkx_labels(G, pos, font_size=8, font_weight="bold", ax=ax)
    nx.draw_networkx_edges(
        G,
        pos,
        edge_color=edge_colors,
        width=2.2,
        arrows=True,
        arrowsize=18,
        connectionstyle="arc3,rad=0.1",
        ax=ax,
    )
    edge_labels = {(u, v): f"₹{d['weight']:,}" for u, v, d in G.edges(data=True)}
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=7, ax=ax)
    ax.axis("off")
    st.pyplot(fig)

    if cycles:
        st.error(f"Circular trading loop flagged: {' → '.join(cycles[0] + [cycles[0][0]])}")
    else:
        st.success("No circular trading loops found in this counterparty network.")

with right_pane:
    st.subheader("Constrained Credit Appraisal Memo (CAM)")
    with st.container(border=True):
        st.markdown(cam_markdown)

    st.info(
        "**Architecture Note:** Every figure above is computed deterministically in `engine.py` "
        "before CAM synthesis—ensuring 0% math hallucination and auditable source citations."
    )