
import time
import numpy as np

from src.ml.predict_gesture import predict_gesture


# Generate a sample with 63 numerical features
sample = np.random.default_rng(42).normal(
    0, 0.1, 63
)

# Warm-up predictions (not included in measurements)
for _ in range(20):
    predict_gesture(sample)


# Measure prediction time
number_of_predictions = 500
prediction_times = []

for _ in range(number_of_predictions):

    start_time = time.perf_counter()

    predict_gesture(sample)

    end_time = time.perf_counter()

    elapsed_ms = (end_time - start_time) * 1000

    prediction_times.append(elapsed_ms)


# Calculate performance metrics
average_time = np.mean(prediction_times)
minimum_time = np.min(prediction_times)
maximum_time = np.max(prediction_times)
median_time = np.median(prediction_times)

predictions_per_second = 1000 / average_time


# Display results
print("\n========== KNN PERFORMANCE RESULTS ==========")

print("Total predictions:", number_of_predictions)

print(f"Average prediction time: {average_time:.4f} ms")
print(f"Median prediction time: {median_time:.4f} ms")
print(f"Minimum prediction time: {minimum_time:.4f} ms")
print(f"Maximum prediction time: {maximum_time:.4f} ms")

print(
    f"Estimated predictions per second: "
    f"{predictions_per_second:.2f}"
)

print("\nPERFORMANCE TEST COMPLETED!")
