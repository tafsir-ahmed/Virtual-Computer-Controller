
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score
)

from src.ml.augmentation import augment_samples


# 1. Load dataset
df = pd.read_csv("data/gesture_dataset.csv")

X = df.drop(columns=["label"]).values
y = df["label"].values


# 2. Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)


# 3. Augment training data
X_train_aug, y_train_aug = augment_samples(
    X_train,
    y_train,
    target_count=350
)


# 4. Define models
models = {
    "Decision Tree": DecisionTreeClassifier(
        criterion="gini",
        max_depth=10,
        random_state=42
    ),

    "KNN": Pipeline([
        ("scaler", StandardScaler()),
        ("knn", KNeighborsClassifier(
            n_neighbors=5,
            weights="distance"
        ))
    ])
}


# 5. Train and evaluate each model
results = []

for name, model in models.items():

    model.fit(X_train_aug, y_train_aug)

    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)
    precision = precision_score(
        y_test, predictions, average="weighted"
    )
    recall = recall_score(
        y_test, predictions, average="weighted"
    )
    f1 = f1_score(
        y_test, predictions, average="weighted"
    )

    results.append({
        "Model": name,
        "Accuracy": accuracy,
        "Precision": precision,
        "Recall": recall,
        "F1-score": f1
    })

    print(f"\n{name} evaluation completed.")


# 6. Display comparison
comparison = pd.DataFrame(results)

print("\n========== MODEL COMPARISON ==========")
print(comparison.to_string(index=False))


# 7. Identify the best model by accuracy
best_model_name = comparison.loc[
    comparison["Accuracy"].idxmax(), "Model"
]

print("\nBest model based on accuracy:", best_model_name)


# 8. Save comparison results
comparison.to_csv(
    "models/model_comparison.csv",
    index=False
)

print("\nComparison saved to models/model_comparison.csv")
