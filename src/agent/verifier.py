
class Verifier:

    def verify_application_opened(self, application, observer):

        is_running = observer.is_application_running(application)

        if is_running:
            print(f"VERIFICATION SUCCESS: {application} is running.")
            return True

        print(f"VERIFICATION FAILED: {application} is not running.")
        return False
