
import os


class Verifier:

    def verify_application_opened(self, application, observer):

        is_running = observer.is_application_running(application)

        if is_running:
            print(f"VERIFICATION SUCCESS: {application} is running.")
            return True

        print(f"VERIFICATION FAILED: {application} is not running.")
        return False

    def verify_file_saved(self, filename, output_directory):

        filename = os.path.basename(filename.strip())

        if not filename.lower().endswith(".txt"):
            filename += ".txt"

        filepath = os.path.join(output_directory, filename)

        if os.path.isfile(filepath):
            print("FILE VERIFICATION SUCCESS:", filepath)
            return True

        print("FILE VERIFICATION FAILED:", filepath)
        return False

    def verify_file_deleted(self, filename, output_directory):

        filename = os.path.basename(filename.strip())

        if not filename.lower().endswith(".txt"):
            filename += ".txt"

        filepath = os.path.join(output_directory, filename)

        if not os.path.exists(filepath):
            print("FILE DELETION VERIFICATION SUCCESS:", filepath)
            return True

        print("FILE DELETION VERIFICATION FAILED:", filepath)
        return False
