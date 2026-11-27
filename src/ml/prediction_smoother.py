
from collections import deque, Counter


class PredictionSmoother:

    def __init__(self, window_size=5, required_votes=4):

        self.predictions = deque(maxlen=window_size)
        self.required_votes = required_votes
        self.current_gesture = None

    def update(self, prediction):

        self.predictions.append(prediction)

        # Accept the first prediction immediately.
        if self.current_gesture is None:
            self.current_gesture = prediction
            return self.current_gesture

        counts = Counter(self.predictions)

        candidate, votes = counts.most_common(1)[0]

        # Switch only when the new gesture gets enough votes.
        if (
            candidate != self.current_gesture
            and votes >= self.required_votes
        ):
            self.current_gesture = candidate

        return self.current_gesture

    def reset(self):

        self.predictions.clear()
        self.current_gesture = None
