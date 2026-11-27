class TaskPlanner:

    def __init__(self):

        self.current_plan = []

    def create_plan(self, goal):

        if goal is None:
            return None

        application = goal["application"]
        action = goal["action"]

        if action == "open":

            self.current_plan = [
                {
                    "step": 1,
                    "action": "check_application",
                    "application": application
                },
                {
                    "step": 2,
                    "action": "launch_application",
                    "application": application
                },
                {
                    "step": 3,
                    "action": "verify_application",
                    "application": application
                }
            ]

        else:

            return None

        return self.current_plan