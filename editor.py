import re
import pandas as pd

def load_samples(path):
    df = pd.read_csv(path).fillna("")
    required = {"sample_id", "editorial_brief", "source_text"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")
    if df["sample_id"].duplicated().any():
        raise ValueError("sample_id values must be unique")
    return df

def apply_safe_edits(text):
    value = str(text)
    value = re.sub(r"[ \t]+", " ", value)
    value = re.sub(r"\s+([,.;:!?])", r"\1", value)
    value = re.sub(r"([,;:!?])([^\s])", r"\1 \2", value)
    value = re.sub(r"\.{2,}", ".", value)
    value = re.sub(r"\bi\b", "I", value)
    value = re.sub(r"\balot\b", "a lot", value, flags=re.IGNORECASE)
    value = re.sub(r"\bteh\b", "the", value, flags=re.IGNORECASE)
    value = re.sub(r"\s+", " ", value).strip()
    if value and value[-1] not in ".!?":
        value += "."
    return value

def analyze_text(text):
    value = str(text).strip()
    words = re.findall(r"\b[\w'-]+\b", value)
    sentences = [s for s in re.split(r"[.!?]+", value) if s.strip()]
    return {"word_count": len(words), "sentence_count": len(sentences)}

def compare_texts(source, edited):
    source_words = analyze_text(source)["word_count"]
    edited_words = analyze_text(edited)["word_count"]
    claim_patterns = [
        r"\b\d+(?:\.\d+)?\s?(?:%|percent|million|billion|thousand)\b",
        r"\b(?:in|on|by)\s+(?:19|20)\d{2}\b",
        r"\b(?:causes?|proves?|guarantees?|always|never)\b"
    ]
    claims = sum(len(re.findall(p, str(edited), flags=re.IGNORECASE)) for p in claim_patterns)
    flags = []
    if source_words and edited_words > source_words * 1.5:
        flags.append("Edited draft is substantially longer; check for added material.")
    if source_words and edited_words < source_words * 0.5:
        flags.append("Edited draft is substantially shorter; check for omitted meaning.")
    if claims:
        flags.append(f"Found {claims} potential factual or absolute claim(s); verify against sources.")
    if not str(edited).strip():
        flags.append("Edited draft is empty.")
    return {"word_count_change": edited_words - source_words, "claim_count": claims, "flags": flags}
