
class TaskPlanner:

    def __init__(self):
        self.current_plan = []

    def create_plan(self, goal, application_running=False):

        if goal is None:
            return None

        application = goal["application"]
        action = goal["action"]

        if action != "open":
            return None

        self.current_plan = []

        if not application_running:

            self.current_plan.append({
                "step": 1,
                "action": "launch_application",
                "application": application
            })

        next_step = len(self.current_plan) + 1

        self.current_plan.append({
            "step": next_step,
            "action": "verify_application",
            "application": application
        })

        return self.current_plan
