class GoalManager:

    def __init__(self):

        self.current_goal = None

    def process_goal(self, user_input):

        user_input = user_input.lower().strip()

        if "calculator" in user_input:

            self.current_goal = {
                "application": "calculator",
                "action": "open"
            }

        elif "notepad" in user_input:

            self.current_goal = {
                "application": "notepad",
                "action": "open"
            }

        elif "file explorer" in user_input:

            self.current_goal = {
                "application": "file_explorer",
                "action": "open"
            }

        else:

            return None

        return self.current_goal