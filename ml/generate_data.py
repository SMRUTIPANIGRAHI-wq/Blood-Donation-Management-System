"""
generate_data.py
-----------------
Creates a synthetic dataset of donor health records to train the eligibility
model on. In a real project you'd use real historical screening data instead
-- this is a stand-in so the ML pipeline has something realistic to learn from.

Eligibility follows real blood-donation screening rules (age, weight,
hemoglobin, days since last donation, health flags) with a bit of random
noise mixed in, so the model has to actually learn the pattern instead of
memorizing a perfect rule.
"""

import numpy as np
import pandas as pd

np.random.seed(42)
N_SAMPLES = 3000


def generate_dataset(n=N_SAMPLES) -> pd.DataFrame:
    age = np.random.randint(16, 75, size=n)
    weight = np.round(np.random.normal(65, 13, size=n), 1).clip(35, 120)
    hemoglobin = np.round(np.random.normal(13.5, 1.8, size=n), 1).clip(8, 18)

    # -1 means "never donated before" (so recency rule doesn't apply)
    days_since_last_donation = np.random.choice(
        list(range(0, 400)) + [-1] * 400, size=n
    )

    has_chronic_condition = np.random.choice([0, 1], size=n, p=[0.85, 0.15])
    has_recent_illness = np.random.choice([0, 1], size=n, p=[0.9, 0.1])

    df = pd.DataFrame({
        "age": age,
        "weight": weight,
        "hemoglobin": hemoglobin,
        "days_since_last_donation": days_since_last_donation,
        "has_chronic_condition": has_chronic_condition,
        "has_recent_illness": has_recent_illness,
    })

    # --- real-world-style eligibility rule ---
    eligible = (
        (df["age"] >= 18) & (df["age"] <= 65) &
        (df["weight"] >= 50) &
        (df["hemoglobin"] >= 12.5) &
        ((df["days_since_last_donation"] >= 90) | (df["days_since_last_donation"] == -1)) &
        (df["has_chronic_condition"] == 0) &
        (df["has_recent_illness"] == 0)
    ).astype(int)

    # Flip ~4% of labels at random to simulate real-world noise / edge-case
    # medical judgement calls, so the model can't just re-derive the rule.
    flip_mask = np.random.rand(n) < 0.04
    eligible = np.where(flip_mask, 1 - eligible, eligible)

    df["eligible"] = eligible
    return df


if __name__ == "__main__":
    data = generate_dataset()
    data.to_csv("data/donors_training_data.csv", index=False)
    print(f"Generated {len(data)} rows -> data/donors_training_data.csv")
    print(data["eligible"].value_counts(normalize=True).rename("proportion"))
