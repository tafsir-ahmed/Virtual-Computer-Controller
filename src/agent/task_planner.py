
class TaskPlanner:

    def __init__(self):
        self.current_plan = []

    def create_plan(self, goal, application_running=False):

        if goal is None:
            return None

        application = goal["application"]
        action = goal["action"]

        self.current_plan = []

        def add_step(action_name, **details):

            step = {
                "step": len(self.current_plan) + 1,
                "action": action_name
            }

            step.update(details)
            self.current_plan.append(step)

        # Existing application-opening workflow
        if action == "open":

            if not application_running:
                add_step(
                    "launch_application",
                    application=application
                )

            add_step(
                "verify_application",
                application=application
            )

        # All Notepad operations
        elif application == "notepad":

            # Start Notepad when needed.
            if not application_running and action != "delete_file":
                add_step(
                    "launch_application",
                    application="notepad"
                )

            # Verify Notepad when the task needs it.
            if action != "delete_file":
                add_step(
                    "verify_application",
                    application="notepad"
                )

            # Write text into the active Notepad document.
            if action == "write_text":

                add_step(
                    "write_text",
                    application="notepad",
                    content=goal["content"]
                )

                if goal.get("filename"):
                    add_step(
                        "save_file",
                        application="notepad",
                        filename=goal["filename"]
                    )

                    add_step(
                        "verify_file",
                        application="notepad",
                        filename=goal["filename"]
                    )

            # Save the active Notepad document.
            elif action == "save_file":

                add_step(
                    "save_file",
                    application="notepad",
                    filename=goal["filename"]
                )

                add_step(
                    "verify_file",
                    application="notepad",
                    filename=goal["filename"]
                )

            # Create a new text file.
            elif action == "create_file":

                add_step(
                    "create_file",
                    application="notepad",
                    filename=goal["filename"]
                )

                add_step(
                    "verify_file",
                    application="notepad",
                    filename=goal["filename"]
                )

            # Open an existing text file.
            elif action == "open_file":

                add_step(
                    "open_file",
                    application="notepad",
                    filename=goal["filename"]
                )

                add_step(
                    "verify_file",
                    application="notepad",
                    filename=goal["filename"]
                )

            # Append text to an existing file.
            elif action == "append_text":

                add_step(
                    "append_text",
                    application="notepad",
                    filename=goal["filename"],
                    content=goal["content"]
                )

                add_step(
                    "verify_file",
                    application="notepad",
                    filename=goal["filename"]
                )

            # Replace text in an existing file.
            elif action == "replace_text":

                add_step(
                    "replace_text",
                    application="notepad",
                    filename=goal["filename"],
                    old_text=goal["old_text"],
                    new_text=goal["new_text"]
                )

                add_step(
                    "verify_file",
                    application="notepad",
                    filename=goal["filename"]
                )

            # Delete an existing file.
            elif action == "delete_file":

                add_step(
                    "delete_file",
                    application="notepad",
                    filename=goal["filename"]
                )

                add_step(
                    "verify_file_deleted",
                    application="notepad",
                    filename=goal["filename"]
                )

            else:
                return None

        else:
            return None

        return self.current_plan
