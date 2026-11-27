
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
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


# 2. Split original data into training and testing sets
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


# 4. Create Decision Tree model
model = DecisionTreeClassifier(
    criterion="gini",
    max_depth=10,
    random_state=42
)


# 5. Train the model
model.fit(X_train_aug, y_train_aug)


# 6. Save the trained model
joblib.dump(model, "models/decision_tree_model.joblib")

print("\nModel saved successfully!")
print("Location: models/decision_tree_model.joblib")


# 7. Predict gestures using unseen test data
y_pred = model.predict(X_test)


# 8. Evaluate the model
print("\n========== DECISION TREE RESULTS ==========")

print("\nAccuracy:")
print(accuracy_score(y_test, y_pred))

print("\nClassification Report:")
print(classification_report(y_test, y_pred))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

print("\nClass Labels:")
print(model.classes_)
