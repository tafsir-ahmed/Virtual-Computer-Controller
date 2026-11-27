import psutil


class ComputerObserver:

    def __init__(self):

        self.process_names = {
            "calculator": ["CalculatorApp.exe", "Calculator.exe"],
            "notepad": ["Notepad.exe"],
            "file_explorer": ["explorer.exe"]
        }

    def is_application_running(self, application):

        if application not in self.process_names:

            print("Unknown application:", application)

            return False

        target_names = self.process_names[application]

        for process in psutil.process_iter(["name"]):

            try:

                process_name = process.info["name"]

                if process_name and process_name.lower() in [
                    name.lower() for name in target_names
                ]:

                    return True

            except (psutil.NoSuchProcess, psutil.AccessDenied):

                continue

        return False