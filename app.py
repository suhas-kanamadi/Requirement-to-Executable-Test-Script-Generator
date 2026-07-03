"""
app.py
------
Streamlit web UI for the RAG-based Test Case Generator.

Run with:
    streamlit run app.py
"""

import streamlit as st
import pandas as pd
import json
import os

from rag_pipeline import run_rag_pipeline, run_direct_pipeline
from evaluator import evaluate

# ─────────────────────────────────────────────────────────────
#  Page config
# ─────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="GenAI Test Case Generator",
    page_icon="🧪",
    layout="wide",
)

# ─────────────────────────────────────────────────────────────
#  Sidebar — API key + settings
# ─────────────────────────────────────────────────────────────

with st.sidebar:
    st.title("⚙️ Settings")
    st.markdown("---")

    api_key = st.text_input(
        "Google Gemini API Key",
        type="password",
        placeholder="AIza...",
        help="Get a free key at https://aistudio.google.com/app/apikey"
    )

    top_k = st.slider(
        "RAG: Number of patterns to retrieve",
        min_value=1, max_value=8, value=4,
        help="How many test patterns to pull from the knowledge base."
    )

    show_debug = st.checkbox("Show debug info (raw LLM output + prompt)", value=False)

    st.markdown("---")
    st.caption("UE23CS342BA4 — Generative AI Project")
    st.caption("RAG-based Test Case Generator")

# ─────────────────────────────────────────────────────────────
#  Sample requirements
# ─────────────────────────────────────────────────────────────

SAMPLE_REQUIREMENTS = {
    "Select a sample...": "",
    "Login feature": "User should be able to login using valid credentials and should see an error message for invalid password.",
    "Password reset": "User should be able to reset their password via a link sent to their registered email address. The link should expire after 24 hours.",
    "Search feature": "Users should be able to search for products using keywords. Results should appear within 3 seconds and display a 'No results found' message when nothing matches.",
    "File upload": "Users should be able to upload profile pictures in JPG or PNG format with a maximum size of 5MB.",
    "Cart update": "When a user changes the quantity of an item in the shopping cart, the cart total should update automatically.",
    "Registration": "New users should be able to register with a unique email address and a password of at least 8 characters.",
}

# ─────────────────────────────────────────────────────────────
#  Main header
# ─────────────────────────────────────────────────────────────

st.title("🧪 GenAI Test Case Generator")
st.markdown(
    "Automatically generate structured software test cases from natural language requirements "
    "using **RAG + Gemini**. Compares RAG output vs direct LLM output."
)

# ─────────────────────────────────────────────────────────────
#  Input section
# ─────────────────────────────────────────────────────────────

st.markdown("---")
st.subheader("📥 Input Requirement")

col1, col2 = st.columns([2, 1])

with col1:
    requirement = st.text_area(
        "Enter your software requirement or user story:",
        height=130,
        placeholder="e.g. User should be able to login using valid credentials and should see an error for invalid password.",
    )

with col2:
    st.markdown("**Or pick a sample:**")
    selected_sample = st.selectbox("Sample requirements", list(SAMPLE_REQUIREMENTS.keys()))
    if selected_sample != "Select a sample..." and not requirement:
        requirement = SAMPLE_REQUIREMENTS[selected_sample]
        st.rerun()

    if selected_sample != "Select a sample...":
        if st.button("Load sample →"):
            requirement = SAMPLE_REQUIREMENTS[selected_sample]
            st.session_state["loaded_req"] = requirement

if "loaded_req" in st.session_state:
    requirement = st.session_state["loaded_req"]

# ─────────────────────────────────────────────────────────────
#  Generate button
# ─────────────────────────────────────────────────────────────

generate_btn = st.button(
    "🚀 Generate Test Cases",
    type="primary",
    disabled=(not requirement.strip() or not api_key.strip()),
)

if not api_key:
    st.info("👈 Enter your Gemini API key in the sidebar to get started.")

if not requirement.strip() and api_key:
    st.warning("Please enter a requirement above.")

# ─────────────────────────────────────────────────────────────
#  Generation + Results
# ─────────────────────────────────────────────────────────────

if generate_btn and requirement.strip() and api_key.strip():

    with st.spinner("🔍 Retrieving test patterns from knowledge base..."):
        try:
            rag_result = run_rag_pipeline(requirement, api_key, top_k=top_k)
        except Exception as e:
            st.error(f"RAG Pipeline error: {e}")
            st.stop()

    with st.spinner("🤖 Running direct LLM (baseline)..."):
        try:
            direct_result = run_direct_pipeline(requirement, api_key)
        except Exception as e:
            st.error(f"Direct pipeline error: {e}")
            st.stop()

    # Store in session state so we can show evaluation
    st.session_state["rag_result"]    = rag_result
    st.session_state["direct_result"] = direct_result
    st.session_state["requirement"]   = requirement

# ─────────────────────────────────────────────────────────────
#  Display results
# ─────────────────────────────────────────────────────────────

if "rag_result" in st.session_state:
    rag_result    = st.session_state["rag_result"]
    direct_result = st.session_state["direct_result"]
    req           = st.session_state["requirement"]

    st.markdown("---")

    # ── Tabs: RAG | Direct | Evaluation | Export ──────────────
    tab_rag, tab_direct, tab_eval, tab_export = st.tabs([
        "🧠 RAG Test Cases",
        "📝 Direct LLM (Baseline)",
        "📊 Evaluation & Comparison",
        "💾 Export",
    ])

    # ── Helper: render one test case as a card ─────────────────
    def render_test_case(tc: dict):
        type_colors = {
            "POSITIVE":  ("✅", "green"),
            "NEGATIVE":  ("❌", "red"),
            "EDGE CASE": ("⚠️", "orange"),
            "UNKNOWN":   ("❓", "grey"),
        }
        emoji, color = type_colors.get(tc.get("type", "UNKNOWN"), ("❓", "grey"))

        with st.container(border=True):
            col_id, col_type = st.columns([3, 1])
            with col_id:
                st.markdown(f"**{tc['id']}** — {tc['title']}")
            with col_type:
                st.markdown(
                    f"<span style='color:{color};font-weight:600'>{emoji} {tc.get('type','UNKNOWN')}</span>",
                    unsafe_allow_html=True
                )

            st.markdown(f"**Preconditions:** {tc.get('preconditions', 'None')}")

            steps = tc.get("steps", [])
            if steps:
                st.markdown("**Steps:**")
                for i, step in enumerate(steps, 1):
                    if step.strip():
                        st.markdown(f"  {i}. {step}")

            st.markdown(f"**Expected Result:** {tc.get('expected_result', 'Not specified')}")

    # ── TAB 1: RAG Test Cases ─────────────────────────────────
    with tab_rag:
        st.subheader("Test Cases (RAG-augmented)")
        st.caption(f"Retrieved {len(rag_result['retrieved_patterns'])} patterns from knowledge base")

        rag_tcs = rag_result.get("test_cases", [])
        if rag_tcs:
            for tc in rag_tcs:
                render_test_case(tc)
        else:
            st.warning("No test cases were parsed. Check the raw output below.")

        if show_debug:
            with st.expander("🔍 Retrieved Patterns"):
                for i, p in enumerate(rag_result["retrieved_patterns"], 1):
                    st.markdown(f"**{i}.** {p}")
            with st.expander("📋 Full Prompt Sent to LLM"):
                st.code(rag_result["prompt"], language="text")
            with st.expander("📄 Raw LLM Output"):
                st.text(rag_result["raw_output"])

    # ── TAB 2: Direct LLM (Baseline) ─────────────────────────
    with tab_direct:
        st.subheader("Test Cases (Direct LLM — no RAG)")
        st.caption("Same requirement, same LLM, no knowledge base retrieval")

        direct_tcs = direct_result.get("test_cases", [])
        if direct_tcs:
            for tc in direct_tcs:
                render_test_case(tc)
        else:
            st.warning("No test cases were parsed. Check the raw output below.")

        if show_debug:
            with st.expander("📋 Full Prompt Sent to LLM"):
                st.code(direct_result["prompt"], language="text")
            with st.expander("📄 Raw LLM Output"):
                st.text(direct_result["raw_output"])

    # ── TAB 3: Evaluation ─────────────────────────────────────
    with tab_eval:
        st.subheader("📊 Evaluation Metrics")
        st.caption("Automated comparison of RAG vs Direct LLM")

        metrics = evaluate(req, rag_result, direct_result)

        # ── Coverage, Completeness, Specificity ───────────────
        m1, m2, m3 = st.columns(3)
        with m1:
            rag_cov    = metrics["requirement_coverage"]["RAG"]
            direct_cov = metrics["requirement_coverage"]["Direct"]
            delta      = round(rag_cov - direct_cov, 1)
            st.metric("Requirement Coverage — RAG", f"{rag_cov}%", delta=f"{delta:+}% vs Direct")

        with m2:
            rag_comp    = metrics["completeness"]["RAG"]
            direct_comp = metrics["completeness"]["Direct"]
            delta2      = round(rag_comp - direct_comp, 1)
            st.metric("Completeness — RAG", f"{rag_comp}%", delta=f"{delta2:+}% vs Direct")

        with m3:
            rag_spec    = metrics["specificity"]["RAG"]
            direct_spec = metrics["specificity"]["Direct"]
            delta3      = round(rag_spec - direct_spec, 1)
            st.metric("Specificity — RAG", f"{rag_spec}%", delta=f"{delta3:+}% vs Direct")

        st.markdown("---")

        # ── Comparison table ──────────────────────────────────
        st.markdown("**Side-by-side comparison:**")
        comparison_data = {
            "Metric": [
                "Requirement Coverage",
                "Completeness",
                "Specificity",
                "Test Types Generated",
            ],
            "RAG": [
                f"{metrics['requirement_coverage']['RAG']}%",
                f"{metrics['completeness']['RAG']}%",
                f"{metrics['specificity']['RAG']}%",
                metrics['type_diversity']['RAG']['diversity_score'],
            ],
            "Direct LLM": [
                f"{metrics['requirement_coverage']['Direct']}%",
                f"{metrics['completeness']['Direct']}%",
                f"{metrics['specificity']['Direct']}%",
                metrics['type_diversity']['Direct']['diversity_score'],
            ],
        }
        st.dataframe(
            pd.DataFrame(comparison_data),
            use_container_width=True,
            hide_index=True,
        )

        # ── Type diversity breakdown ──────────────────────────
        st.markdown("---")
        st.markdown("**Test type distribution:**")
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("*RAG pipeline*")
            rag_div = metrics["type_diversity"]["RAG"]
            for t in ["POSITIVE", "NEGATIVE", "EDGE CASE"]:
                count = rag_div.get(t, 0)
                st.markdown(f"- {t}: {'✅' * count if count else '❌ missing'}")

        with c2:
            st.markdown("*Direct LLM*")
            dir_div = metrics["type_diversity"]["Direct"]
            for t in ["POSITIVE", "NEGATIVE", "EDGE CASE"]:
                count = dir_div.get(t, 0)
                st.markdown(f"- {t}: {'✅' * count if count else '❌ missing'}")

        st.markdown("---")
        st.info(
            "💡 **Metric definitions:**\n\n"
            "- **Requirement Coverage** — % of meaningful requirement keywords found in generated test cases.\n"
            "- **Completeness** — % of test case fields (id, title, preconditions, steps, expected result) that are filled.\n"
            "- **Specificity** — % of requirement keywords that appear specifically in steps and expected results.\n"
            "- **Test Types** — Whether all 3 types (Positive, Negative, Edge) were generated."
        )

    # ── TAB 4: Export ─────────────────────────────────────────
    with tab_export:
        st.subheader("💾 Export Test Cases")

        export_format = st.radio(
            "Export format:",
            ["CSV", "JSON"],
            horizontal=True
        )

        all_tcs = []
        for tc in rag_result.get("test_cases", []):
            all_tcs.append({
                "Pipeline": "RAG",
                "ID": tc["id"],
                "Title": tc["title"],
                "Type": tc["type"],
                "Preconditions": tc["preconditions"],
                "Steps": " | ".join(tc["steps"]),
                "Expected Result": tc["expected_result"],
            })
        for tc in direct_result.get("test_cases", []):
            all_tcs.append({
                "Pipeline": "Direct LLM",
                "ID": tc["id"],
                "Title": tc["title"],
                "Type": tc["type"],
                "Preconditions": tc["preconditions"],
                "Steps": " | ".join(tc["steps"]),
                "Expected Result": tc["expected_result"],
            })

        df = pd.DataFrame(all_tcs)
        st.dataframe(df, use_container_width=True, hide_index=True)

        if export_format == "CSV":
            csv_data = df.to_csv(index=False).encode("utf-8")
            st.download_button(
                "⬇️ Download CSV",
                data=csv_data,
                file_name="test_cases.csv",
                mime="text/csv",
            )
        else:
            json_data = json.dumps(all_tcs, indent=2).encode("utf-8")
            st.download_button(
                "⬇️ Download JSON",
                data=json_data,
                file_name="test_cases.json",
                mime="application/json",
            )
