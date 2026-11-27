
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

from src.ml.augmentation import augment_samples


# 1. Load dataset
df = pd.read_csv("data/gesture_dataset.csv")

X = df.drop(columns=["label"]).values
y = df["label"].values


# 2. Split original data
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)


# 3. Augment training data only
X_train_aug, y_train_aug = augment_samples(
    X_train,
    y_train,
    target_count=350
)


# 4. Create KNN pipeline
model = Pipeline([
    ("scaler", StandardScaler()),
    ("knn", KNeighborsClassifier(
        n_neighbors=5,
        weights="distance"
    ))
])


# 5. Train model
model.fit(X_train_aug, y_train_aug)


# 6. Save trained model
joblib.dump(model, "models/knn_model.joblib")

print("\nKNN model saved successfully!")


# 7. Predict unseen test data
y_pred = model.predict(X_test)


# 8. Evaluate model
print("\n========== KNN RESULTS ==========")

print("\nAccuracy:")
print(accuracy_score(y_test, y_pred))

print("\nClassification Report:")
print(classification_report(y_test, y_pred))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

print("\nClass Labels:")
print(model.classes_)
