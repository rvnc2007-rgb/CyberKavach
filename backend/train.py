# backend/train.py
import os
import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import SGDClassifier
from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.metrics import classification_report, accuracy_score

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "processed", "unified_dataset.csv")
MODEL_DIR = os.path.join(BASE_DIR, "models")
MODEL_PATH = os.path.join(MODEL_DIR, "ml_model.joblib")

# Preserves Indic matras (Devanagari, Telugu, Bengali), URLs, and +country codes
UNICODE_WORD_PATTERN = r'https?://[^\s]+|\+[0-9]+|[^\s!"#$%&\'()*+,\-./:;<=>?@[\]^_`{|}~।॥]+'


# Target per-(language, label) count in X_train so Indic vocabulary is never pruned
MIN_SAMPLES_PER_LANG_CLASS = 1500
MAX_EN_SAMPLES_PER_CLASS = 60000  # Keeps RAM & training fast while preserving full diversity


def balance_training_split(train_df: pd.DataFrame, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    balanced_parts = []

    for (lang, label), group in train_df.groupby(["language", "label"]):
        n = len(group)
        if lang == "en" and n > MAX_EN_SAMPLES_PER_CLASS:
            balanced_parts.append(group.sample(n=MAX_EN_SAMPLES_PER_CLASS, random_state=seed))
        elif lang != "en" and n < MIN_SAMPLES_PER_LANG_CLASS:
            idx = rng.choice(group.index.to_numpy(), size=MIN_SAMPLES_PER_LANG_CLASS, replace=True)
            balanced_parts.append(group.loc[idx])
        else:
            balanced_parts.append(group)

    return pd.concat(balanced_parts, ignore_index=True).sample(frac=1.0, random_state=seed)


def train():
    os.makedirs(MODEL_DIR, exist_ok=True)
    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError(f"Run prepare_data.py first! Missing {DATA_PATH}")

    print("=" * 60)
    print("LOADING UNIFIED MULTILINGUAL DATASET...")
    print("=" * 60)

    df = pd.read_csv(DATA_PATH, keep_default_na=False, low_memory=False, encoding="utf-8")
    required_columns = {"text", "label"}
    missing_columns = required_columns.difference(df.columns)
    if missing_columns:
        raise ValueError(f"Dataset is missing required columns: {', '.join(sorted(missing_columns))}")
    if df.empty:
        raise ValueError("Dataset is empty. Run generate_multilingual_data.py and prepare_data.py first.")

    df["text"] = df["text"].astype(str).str.strip()
    df = df[df["text"] != ""]
    df["label"] = pd.to_numeric(df["label"], errors="coerce").fillna(0).astype(int)
    if "language" not in df.columns:
        df["language"] = "en"
    df["language"] = df["language"].astype(str).str.strip().replace("", "en")

    present_labels = set(df["label"].unique())
    if not present_labels.issuperset({0, 1}) or len(present_labels) != 2:
        raise ValueError("Training requires both HAM (label 0) and SPAM/SCAM (label 1) samples.")
    if len(df) < 5:
        raise ValueError("Dataset has too few valid rows for a held-out train/test split.")

    # Stratify jointly by language + label so every language is represented in test
    df["strata"] = df["language"] + "_" + df["label"].astype(str)
    counts = df["strata"].value_counts()
    rare_strata = counts[counts < 2].index

    rare_df = df[df["strata"].isin(rare_strata)]
    main_df = df[~df["strata"].isin(rare_strata)]
    if main_df.empty:
        raise ValueError("Dataset needs at least two samples in a language/label stratum.")

    train_df, test_df = train_test_split(
        main_df, test_size=0.20, random_state=42, stratify=main_df["strata"]
    )
    if len(rare_df) > 0:
        train_df = pd.concat([train_df, rare_df], ignore_index=True)

    # Upsample non-English languages ONLY in train_df (test_df stays 100% untouched!)
    train_balanced = balance_training_split(train_df)

    print(f"Raw Train: {len(train_df):,} | Balanced Train: {len(train_balanced):,} | Held-out Test: {len(test_df):,}")

    pipeline = Pipeline([
        ("features", FeatureUnion([("word_tfidf", TfidfVectorizer(max_features=60000,ngram_range=(1, 2),sublinear_tf=True,token_pattern=UNICODE_WORD_PATTERN,lowercase=True,)),
        ("char_tfidf", TfidfVectorizer(
            analyzer="char_wb",
                ngram_range=(3, 5),
                max_features=60000,
                sublinear_tf=True,
                lowercase=True,
            )),
        ])),  # type: ignore[arg-type]
        ("clf", SGDClassifier(
            loss="log_loss",
            penalty="l2",
            alpha=1e-5,
            max_iter=1000,
            tol=1e-3,
            class_weight="balanced",
            random_state=42,
        )),
    ])

    print("\nTraining multilingual Word+Char TF-IDF + SGDClassifier...")
    pipeline.fit(train_balanced["text"], train_balanced["label"])

    print("\nEvaluating on untouched held-out test set...")
    y_pred = pipeline.predict(test_df["text"])
    acc = accuracy_score(test_df["label"], y_pred)
    print(f"\nOverall Test Accuracy: {acc * 100:.2f}%\n")
    print(classification_report(test_df["label"], y_pred, target_names=["HAM (0)", "SPAM/SCAM (1)"]))

    # Per-language evaluation breakdown
    print("Per-Language Evaluation:")
    test_eval = test_df.copy()
    test_eval["pred"] = y_pred
    for lang, grp in test_eval.groupby("language"):
        lang_acc = accuracy_score(grp["label"], grp["pred"])
        print(f"  [{lang}] samples={len(grp):,} | accuracy={lang_acc * 100:.2f}%")

    joblib.dump(pipeline, MODEL_PATH)
    print(f"\nMultilingual model saved to: {MODEL_PATH}")


if __name__ == "__main__":
    train()