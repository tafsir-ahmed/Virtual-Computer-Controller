
import joblib
import numpy as np


# 1. Load the trained KNN model
MODEL_PATH = "models/knn_model.joblib"

model = joblib.load(MODEL_PATH)


# 2. Predict a gesture from 63 hand-landmark features
def predict_gesture(features):

    features = np.asarray(features, dtype=float)

    # Check that we received exactly 63 features
    if features.size != 63:
        raise ValueError(
            f"Expected 63 features, received {features.size}"
        )

    # Check for invalid numerical values
    if not np.all(np.isfinite(features)):
        raise ValueError("Features contain invalid values")

    # Reshape features for the ML model
    features = features.reshape(1, -1)

    # Predict gesture
    prediction = model.predict(features)[0]

    # Calculate prediction confidence
    probabilities = model.predict_proba(features)[0]
    confidence = np.max(probabilities)

    return prediction, confidence


# 3. Display model information
if __name__ == "__main__":

    print("KNN model loaded successfully!")

    print("\nRecognized gestures:")

    for gesture in model.classes_:
        print("-", gesture)

    print("\nPrediction function is ready!")
