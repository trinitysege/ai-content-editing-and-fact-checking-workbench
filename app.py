import pandas as pd
import streamlit as st
from pathlib import Path
from editor import apply_safe_edits, analyze_text, compare_texts, load_samples

ROOT = Path(__file__).parent
st.set_page_config(page_title="AI Content Editing Workbench", layout="wide")
st.title("AI Content Editing & Quality Workbench")
st.caption("Portfolio simulation • Copy editing • Style consistency • Claim review • Human approval")

samples = load_samples(ROOT / "data" / "editing_samples.csv")
sample_id = st.sidebar.selectbox("Load a sample assignment", ["Custom draft"] + samples["sample_id"].tolist())
if sample_id == "Custom draft":
    source_default = ""
    brief = "Edit for clarity while preserving meaning."
else:
    row = samples[samples.sample_id == sample_id].iloc[0]
    source_default = row["source_text"]
    brief = row["editorial_brief"]

if st.session_state.get("current_sample_id") != sample_id:
    st.session_state.current_sample_id = sample_id
    st.session_state.edited_text = source_default

st.subheader("Editorial brief")
st.write(brief)
source = st.text_area("Source draft", value=source_default, height=200)
if st.button("Generate safe copy-edit suggestions"):
    st.session_state.edited_text = apply_safe_edits(source)
    st.success("A rule-based first-pass edit is ready. Review every change before approval.")

left, right = st.columns(2)
with left:
    st.markdown("### Original")
    original_metrics = analyze_text(source)
    st.metric("Word count", original_metrics["word_count"])
    st.write(f"Sentences: {original_metrics['sentence_count']}")
with right:
    st.markdown("### Edited draft")
    st.text_area("Edit and approve the text here", key="edited_text", height=200)
    edited = st.session_state.edited_text
    edited_metrics = analyze_text(edited)
    st.metric("Edited word count", edited_metrics["word_count"])
    st.write(f"Sentences: {edited_metrics['sentence_count']}")

if source.strip() and edited.strip():
    comparison = compare_texts(source, edited)
    st.markdown("### Quality and fact-preservation checks")
    c1,c2,c3 = st.columns(3)
    c1.metric("Word-count change", f"{comparison['word_count_change']:+d}")
    c2.metric("Potential factual claims", comparison["claim_count"])
    c3.metric("Review flags", len(comparison["flags"]))
    for flag in comparison["flags"]:
        st.warning(flag)
    st.info("Claim detection is a review prompt, not a fact-check. Verify names, dates, statistics, quotations and causal claims against reliable sources.")
    approval = st.checkbox("I reviewed meaning, factual claims, tone and source requirements.")
    if st.button("Export approved editing report", disabled=not approval):
        report = pd.DataFrame([{
            "sample_id": sample_id, "editorial_brief": brief,
            "source_text": source, "edited_text": edited,
            "word_count_change": comparison["word_count_change"],
            "potential_claims": comparison["claim_count"],
            "review_flags": " | ".join(comparison["flags"]),
            "human_approved": approval
        }])
        st.download_button("Download editing report CSV", report.to_csv(index=False),
                           "content_editing_review.csv", "text/csv")
