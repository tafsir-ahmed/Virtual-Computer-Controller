import subprocess


class TaskExecutor:

    def __init__(self):

        self.applications = {
            "calculator": "calc.exe",
            "notepad": "notepad.exe",
            "file_explorer": "explorer.exe"
        }

    def execute_action(self, action):

        if action is None:
            return False

        action_type = action["action"]
        application = action["application"]

        if action_type == "launch_application":

            if application not in self.applications:
                print("Unknown application:", application)
                return False

            command = self.applications[application]

            try:

                subprocess.Popen(command)

                print(f"Successfully launched {application}")

                return True

            except OSError as error:

                print("Application launch failed:", error)

                return False

        print("Unsupported action:", action_type)

        return False