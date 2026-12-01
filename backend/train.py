# backend/train.py
import os
import joblib
import numpy as np
import pandas as pd
from typing import cast
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.base import TransformerMixin
from sklearn.linear_model import SGDClassifier
from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.metrics import classification_report, accuracy_score

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "processed", "unified_dataset.csv")
MODEL_DIR = os.path.join(BASE_DIR, "models")
MODEL_PATH = os.path.join(MODEL_DIR, "ml_model.joblib")

UNICODE_WORD_PATTERN = r'https?://[^\s]+|\+[0-9]+|[^\s!"#$%&\'()*+,\-./:;<=>?@\[\\\]^_`{|}~।॥]+'

MIN_SAMPLES_PER_LANG_CLASS = 1500
MAX_EN_SAMPLES_PER_CLASS = 60000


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
    print("LOADING UNIFIED DATASET...")
    print("=" * 60)

    df = pd.read_csv(DATA_PATH, keep_default_na=False, low_memory=False, encoding="utf-8")
    df["text"] = df["text"].astype(str).str.strip()
    df = df[df["text"] != ""]
    df["label"] = pd.to_numeric(df["label"], errors="coerce").fillna(0).astype(int)
    if "language" not in df.columns:
        df["language"] = "en"
    df["language"] = df["language"].astype(str).str.strip().replace("", "en")

    df["strata"] = df["language"] + "_" + df["label"].astype(str)
    counts = df["strata"].value_counts()
    rare_strata = counts[counts < 2].index

    rare_df = df[df["strata"].isin(rare_strata)]
    main_df = df[~df["strata"].isin(rare_strata)]

    train_df, test_df = train_test_split(
        main_df, test_size=0.20, random_state=42, stratify=main_df["strata"]
    )
    if len(rare_df) > 0:
        train_df = pd.concat([train_df, rare_df], ignore_index=True)

    train_balanced = balance_training_split(train_df)

    print(
        f"Raw Train: {len(train_df):,} | Balanced Train: {len(train_balanced):,} | "
        f"Held-out Test: {len(test_df):,}"
    )

    pipeline = Pipeline([
        ("features", FeatureUnion([
            ("word_tfidf", cast(TransformerMixin, TfidfVectorizer(
                max_features=60000,
                ngram_range=(1, 2),
                sublinear_tf=True,
                token_pattern=UNICODE_WORD_PATTERN,
                lowercase=True,
            ))),
            ("char_tfidf", cast(TransformerMixin, TfidfVectorizer(
                analyzer="char_wb",
                ngram_range=(3, 5),
                max_features=60000,
                sublinear_tf=True,
                lowercase=True,
            ))),
        ])),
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

    print("\nTraining Word + Char TF-IDF + SGDClassifier...")
    pipeline.fit(train_balanced["text"], train_balanced["label"])

    print("\nEvaluating on untouched held-out test set...")
    y_pred = pipeline.predict(test_df["text"])
    acc = accuracy_score(test_df["label"], y_pred)
    print(f"\nOverall Test Accuracy: {acc * 100:.2f}%\n")
    print(classification_report(test_df["label"], y_pred, target_names=["HAM (0)", "SPAM/SCAM (1)"]))

    print("Per-Language Evaluation:")
    test_eval = test_df.copy()
    test_eval["pred"] = y_pred
    for lang, grp in test_eval.groupby("language"):
        lang_acc = accuracy_score(grp["label"], grp["pred"])
        print(f"  [{lang}] samples={len(grp):,} | accuracy={lang_acc * 100:.2f}%")

    joblib.dump(pipeline, MODEL_PATH)
    print(f"\nUpdated model exported to: {MODEL_PATH}")


if __name__ == "__main__":
    train()