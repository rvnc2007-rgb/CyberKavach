# backend/prepare_data.py
import os
import glob
import json
import unicodedata
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")
OUTPUT_FILE = os.path.join(PROCESSED_DIR, "unified_dataset.csv")


def normalize_text(val) -> str:
    s = unicodedata.normalize("NFC", str(val)).strip()
    return " ".join(s.split())


def normalize_label(val) -> int:
    s = str(val).strip().lower()
    if s in ["1", "1.0", "spam", "scam", "fraud", "phishing", "bad", "malicious", "true"]:
        return 1
    return 0


def find_columns(df):
    # Handle Kaggle spam.csv columns (v1 = label, v2 = text)
    if "v1" in df.columns and "v2" in df.columns:
        return "v2", "v1"

    text_candidates = ["text", "message", "description", "content", "sms", "url", "body", "tweet", "email"]
    label_candidates = ["label", "target", "class", "category", "type", "is_scam", "status"]

    text_col = next((c for c in df.columns if c.lower() in text_candidates), df.columns[0])
    label_col = next((c for c in df.columns if c.lower() in label_candidates), df.columns[-1])
    return text_col, label_col


def prepare_all_data():
    os.makedirs(PROCESSED_DIR, exist_ok=True)
    dfs = []

    print("=" * 60)
    print("CYBERKAVACH: PREPARING UNIFIED MULTILINGUAL + ENGLISH DATASET")
    print("=" * 60)

    # 1. Core Indian telecom & everyday rules
    custom_rules = pd.DataFrame({
        "text": [
            "+92 300 1234567", "+855 96 123456", "+856 20 123456", "+234 80 123456",
            "1401234567", "111-11-1111", "0000000000", "1234567890",
            "+91 9848022338", "9823012345", "9440112233", "1600123456",
            "Mom, reached college safely. Will call later.",
            "Your OTP for Swiggy order is 581902. Valid for 10 minutes.",
            "Rs. 450 debited from A/C XX1234 via UPI on 18-Oct-2026.",
            "Are you available for the team meeting at 4 PM?"
        ],
        "label": [1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0],
        "language": ["en"] * 16,
    })
    dfs.append(custom_rules)

    # 2. Ingest Multilingual Dataset (Hindi, Telugu, Bengali, Marathi, English)
    multi_csv = os.path.join(RAW_DIR, "multilingual_scam_dataset.csv")
    if os.path.exists(multi_csv) and os.path.getsize(multi_csv) > 0:
        print(f"Reading Multilingual Dataset: {multi_csv}")
        mdf = pd.read_csv(multi_csv, encoding="utf-8")
        cleaned_m = pd.DataFrame({
            "text": mdf["text"].apply(normalize_text),
            "label": mdf["label"].apply(normalize_label),
            "language": mdf["language"].astype(str).str.strip().str.lower(),
        })
        dfs.append(cleaned_m)
        print(f"  -> Ingested {len(cleaned_m):,} multilingual samples")

    # 3. Ingest UCI SMS Spam Collection (TSV: SMSSpamCollection)
    uci_tsv = os.path.join(RAW_DIR, "SMSSpamCollection")
    if os.path.exists(uci_tsv):
        print(f"Reading UCI SMS Spam Collection (TSV): {uci_tsv}")
        udf = pd.read_csv(uci_tsv, sep="\t", header=None, names=["label", "text"], encoding="utf-8", on_bad_lines="skip")
        cleaned_u = pd.DataFrame({
            "text": udf["text"].apply(normalize_text),
            "label": udf["label"].apply(normalize_label),
            "language": "en",
        })
        dfs.append(cleaned_u)
        print(f"  -> Ingested {len(cleaned_u):,} UCI English SMS samples")

    # 4. Ingest UCI / Kaggle English Spam CSVs (e.g., uci_sms_spam.csv or spam.csv)
    english_csvs = sorted(set(
        glob.glob(os.path.join(RAW_DIR, "*uci*sms*.csv")) +
        glob.glob(os.path.join(RAW_DIR, "*sms_spam*.csv")) +
        glob.glob(os.path.join(RAW_DIR, "spam.csv"))
    ))
    for path in english_csvs:
        print(f"Reading English SMS CSV: {path}")
        edf = pd.read_csv(path, encoding="latin1", on_bad_lines="skip")
        t_col, l_col = find_columns(edf)
        cleaned_e = pd.DataFrame({
            "text": edf[t_col].apply(normalize_text),
            "label": edf[l_col].apply(normalize_label),
            "language": "en",
        })
        dfs.append(cleaned_e)
        print(f"  -> Ingested {len(cleaned_e):,} English samples from {os.path.basename(path)}")

    # 5. Ingest Indian Scam CSVs
    for path in glob.glob(os.path.join(RAW_DIR, "*Indian_Online_Scam*.csv")):
        print(f"Reading Indian Scam CSV: {path}")
        df = pd.read_csv(path, encoding="utf-8", on_bad_lines="skip")
        t_col, l_col = find_columns(df)
        dfs.append(pd.DataFrame({
            "text": df[t_col].apply(normalize_text),
            "label": df[l_col].apply(normalize_label),
            "language": "en",
        }))

    # 6. Ingest Indian Scam JSONs
    for path in glob.glob(os.path.join(RAW_DIR, "*Indian_Online_Scam*.json")):
        print(f"Reading Indian Scam JSON: {path}")
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            df = pd.DataFrame(data) if isinstance(data, list) else pd.DataFrame([data])
            t_col, l_col = find_columns(df)
            dfs.append(pd.DataFrame({
                "text": df[t_col].apply(normalize_text),
                "label": df[l_col].apply(normalize_label),
                "language": "en",
            }))
        except Exception as e:
            print(f"  -> Skipped JSON ({e})")

    # 7. Ingest final_dataset.csv in chunks (if present)
    final_csv = os.path.join(RAW_DIR, "final_dataset.csv")
    if os.path.exists(final_csv):
        print("Reading final_dataset.csv in chunks...")
        total_rows = 0
        for i, chunk in enumerate(pd.read_csv(final_csv, chunksize=50000, low_memory=False, on_bad_lines="skip"), 1):
            t_col, l_col = find_columns(chunk)
            sub = pd.DataFrame({
                "text": chunk[t_col].apply(normalize_text),
                "label": chunk[l_col].apply(normalize_label),
                "language": "en",
            })
            dfs.append(sub)
            total_rows += len(sub)
            if i % 5 == 0:
                print(f"  ...processed {total_rows:,} rows")
        print(f"  -> Ingested {total_rows:,} rows from final_dataset.csv")

    # 8. Merge, clean, deduplicate (keep multilingual rows first so their language tag is preserved)
    full_df = pd.concat(dfs, ignore_index=True)
    full_df = full_df.dropna(subset=["text", "label"])
    full_df = full_df[full_df["text"] != ""]
    full_df = full_df.drop_duplicates(subset=["text"], keep="first").reset_index(drop=True)

    full_df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8")
    print("\n" + "=" * 60)
    print(f"SUCCESS! Saved {len(full_df):,} unique samples to {OUTPUT_FILE}")
    print("\nBreakdown by language & label (0=HAM, 1=SPAM/SCAM):")
    print(full_df.groupby(["language", "label"]).size().unstack(fill_value=0))
    print("=" * 60)


if __name__ == "__main__":
    prepare_all_data()