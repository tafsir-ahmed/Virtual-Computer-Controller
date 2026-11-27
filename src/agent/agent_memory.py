
import json
from pathlib import Path
from datetime import datetime, timezone


class AgentMemory:

    def __init__(self, memory_file="data/agent_memory.json"):

        self.memory_file = Path(memory_file)

        self.memory_file.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        if self.memory_file.exists():

            with open(self.memory_file, "r", encoding="utf-8") as file:
                self.history = json.load(file)

            if not isinstance(self.history, list):
                raise ValueError("Memory file must contain a list")

        else:
            self.history = []
            self._save()

    def record_event(
        self,
        action,
        status,
        recovery_attempts=0,
        details=None
    ):

        event = {
            "application": action["application"],
            "action": action["action"],
            "status": status,
            "recovery_attempts": recovery_attempts,
            "details": details,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }

        self.history.append(event)

        self._save()

        print(f"Memory recorded: {status}")

    def get_history(self):

        return self.history.copy()

    def get_successful_actions(self):

        return [
            event for event in self.history
            if event["status"] == "success"
        ]

    def get_latest_event(self, application):

        for event in reversed(self.history):

            if event["application"] == application:
                return event

        return None

    def count_failures(self, application):

        failure_count = 0

        for event in self.history:

            if (
                event["application"] == application
                and event["status"] == "failed"
            ):
                failure_count += 1

        return failure_count

    def _save(self):

        with open(self.memory_file, "w", encoding="utf-8") as file:

            json.dump(
                self.history,
                file,
                indent=4
            )
