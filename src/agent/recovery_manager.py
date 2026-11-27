
class RecoveryManager:

    def __init__(self, max_retries=2):

        self.max_retries = max_retries
        self.retry_counts = {}

    def should_retry(self, action, failure_type="temporary"):

        # Permanent failures should not be retried.
        if failure_type == "permanent":

            print("Permanent failure detected. Recovery stopped.")

            return False

        # Reject unknown failure categories.
        if failure_type not in ["temporary", "verification"]:

            raise ValueError(
                f"Unknown failure type: {failure_type}"
            )

        action_key = (
            action["action"],
            action["application"]
        )

        attempts = self.retry_counts.get(action_key, 0)

        if attempts < self.max_retries:

            self.retry_counts[action_key] = attempts + 1

            print(
                f"Recovery attempt "
                f"{self.retry_counts[action_key]} "
                f"of {self.max_retries}"
            )

            return True

        print("Maximum retry attempts reached.")

        return False

    def reset(self, action):

        action_key = (
            action["action"],
            action["application"]
        )

        self.retry_counts.pop(action_key, None)
