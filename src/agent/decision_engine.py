class DecisionEngine:

    def __init__(self):

        self.current_step = 0

    def get_next_action(self, plan, completed_steps):

        if not plan:
            return None

        # Find the first step that has not been completed
        for step in plan:

            step_number = step["step"]

            if step_number not in completed_steps:

                self.current_step = step_number

                return step

        # All steps are completed
        return None