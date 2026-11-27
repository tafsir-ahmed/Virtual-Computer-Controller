
from src.ml.prediction_smoother import PredictionSmoother


smoother = PredictionSmoother(window_size=5)

test_predictions = [
    "MOVE",
    "MOVE",
    "PAUSE",
    "MOVE",
    "MOVE"
]

print("Testing prediction smoothing:\n")

for prediction in test_predictions:

    result = smoother.update(prediction)

    print(
        f"Raw: {prediction:10} "
        f"Smoothed: {result}"
    )
