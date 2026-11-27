
import numpy as np


def augment_samples(X, y, target_count=350, noise_level=0.01):
    """
    Generate additional training samples for minority classes.

    X: Numerical landmark features.
    y: Gesture labels.
    target_count: Desired samples per class.
    noise_level: Small amount of numerical noise.
    """

    X = np.asarray(X, dtype=float)
    y = np.asarray(y)

    rng = np.random.default_rng(42)

    augmented_X = [sample.copy() for sample in X]
    augmented_y = list(y)

    classes, counts = np.unique(y, return_counts=True)

    print("\nBefore augmentation:")

    for gesture, count in zip(classes, counts):
        print(f"{gesture}: {count}")

    for gesture, count in zip(classes, counts):

        if count >= target_count:
            continue

        # Select original samples of this gesture.
        class_samples = X[y == gesture]

        needed = target_count - count

        # Generate synthetic variations.
        for _ in range(needed):

            original = class_samples[
                rng.integers(0, len(class_samples))
            ]

            noise = rng.normal(
                loc=0.0,
                scale=noise_level,
                size=original.shape
            )

            synthetic_sample = original + noise

            augmented_X.append(synthetic_sample)
            augmented_y.append(gesture)

    augmented_X = np.array(augmented_X)
    augmented_y = np.array(augmented_y)

    print("\nAfter augmentation:")

    classes, counts = np.unique(
        augmented_y,
        return_counts=True
    )

    for gesture, count in zip(classes, counts):
        print(f"{gesture}: {count}")

    return augmented_X, augmented_y
