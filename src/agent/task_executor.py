
import subprocess
import ctypes
import psutil
import pyautogui
import os
import time


class TaskExecutor:

    def __init__(self):

        self.applications = {
            "calculator": "calc.exe",
            "notepad": "notepad.exe",
            "file_explorer": "explorer.exe"
        }

        self.last_launched_application = None

        self.output_directory = os.path.abspath("agent_output")

        os.makedirs(self.output_directory, exist_ok=True)

        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.3

    # --------------------------------------------------
    # SAFE FILE PATH
    # --------------------------------------------------

    def get_safe_filepath(self, filename):

        if not isinstance(filename, str) or not filename.strip():
            raise ValueError("Invalid filename.")

        filename = os.path.basename(filename.strip().strip('"'))

        if filename in ("", ".", ".."):
            raise ValueError("Invalid filename.")

        if not filename.lower().endswith(".txt"):
            filename += ".txt"

        filepath = os.path.abspath(
            os.path.join(self.output_directory, filename)
        )

        if os.path.commonpath(
            [self.output_directory, filepath]
        ) != self.output_directory:
            raise ValueError("File path is outside the output directory.")

        return filepath

    # --------------------------------------------------
    # ACTION DISPATCHER
    # --------------------------------------------------

    def execute_action(self, action):

        if action is None:
            return False

        action_type = action["action"]
        application = action.get("application")

        if action_type == "launch_application":

            if application not in self.applications:
                print("Unknown application:", application)
                return False

            try:

                subprocess.Popen(self.applications[application])

                self.last_launched_application = application

                print(f"Successfully launched {application}")
                return True

            except OSError as error:

                print("Application launch failed:", error)
                return False

        elif action_type == "write_text":
            return self.write_text(action["content"])

        elif action_type == "save_file":
            return self.save_file(action["filename"])

        elif action_type == "create_file":
            return self.create_file(action["filename"])

        elif action_type == "open_file":
            return self.open_file(action["filename"])

        elif action_type == "append_text":
            return self.append_text(
                action["filename"],
                action["content"]
            )

        elif action_type == "replace_text":
            return self.replace_text(
                action["filename"],
                action["old_text"],
                action["new_text"]
            )

        elif action_type == "delete_file":
            return self.delete_file(action["filename"])

        print("Unsupported action:", action_type)
        return False

    # --------------------------------------------------
    # ACTIVATE NOTEPAD WINDOW
    # --------------------------------------------------

    def activate_notepad(self):

        try:

            user32 = ctypes.windll.user32

            notepad_windows = []

            def enum_callback(hwnd, lparam):

                if not user32.IsWindowVisible(hwnd):
                    return True

                title_buffer = ctypes.create_unicode_buffer(512)

                user32.GetWindowTextW(
                    hwnd,
                    title_buffer,
                    len(title_buffer)
                )

                if not title_buffer.value:
                    return True

                process_id = ctypes.c_ulong()

                user32.GetWindowThreadProcessId(
                    hwnd,
                    ctypes.byref(process_id)
                )

                try:

                    process_name = psutil.Process(
                        process_id.value
                    ).name().lower()

                    if process_name == "notepad.exe":
                        notepad_windows.append(hwnd)

                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass

                return True

            callback_type = ctypes.WINFUNCTYPE(
                ctypes.c_bool,
                ctypes.c_void_p,
                ctypes.c_void_p
            )

            callback = callback_type(enum_callback)

            user32.EnumWindows(callback, 0)

            if not notepad_windows:
                print("No visible Notepad window found.")
                return False

            hwnd = notepad_windows[0]

            user32.ShowWindow(hwnd, 9)
            user32.BringWindowToTop(hwnd)
            user32.SetForegroundWindow(hwnd)

            time.sleep(0.5)

            foreground_window = user32.GetForegroundWindow()

            if foreground_window == hwnd:

                print("Notepad successfully activated.")
                return True

            print("Could not activate Notepad.")
            return False

        except Exception as error:

            print("Notepad activation failed:", error)
            return False

    # --------------------------------------------------
    # WRITE TEXT INTO NOTEPAD
    # --------------------------------------------------

    def write_text(self, content):

        if not isinstance(content, str) or not content:
            print("No text provided.")
            return False

        try:

            if not self.activate_notepad():
                return False

            pyautogui.write(content, interval=0.02)

            print("Text sent to Notepad.")
            return True

        except Exception as error:

            print("Text entry failed:", error)
            return False

    # --------------------------------------------------
    # SAVE ACTIVE NOTEPAD DOCUMENT
    # --------------------------------------------------

    def save_file(self, filename):

        try:

            filepath = self.get_safe_filepath(filename)

            if not self.activate_notepad():
                return False

            # Check whether the requested file already exists.
            if os.path.isfile(filepath):

                print("File already exists.")

                # Save the currently open Notepad document.
                pyautogui.hotkey("ctrl", "s")

                time.sleep(1.5)

                print("Save command sent to Notepad:", filepath)
                return True

            # Save a new document using Save As.
            pyautogui.hotkey("ctrl", "shift", "s")

            time.sleep(1.5)

            pyautogui.write(filepath, interval=0.02)

            time.sleep(0.5)

            pyautogui.press("enter")

            time.sleep(1.5)

            if os.path.isfile(filepath):

                print("File saved successfully:", filepath)
                return True

            print("Save operation did not create the expected file.")
            return False

        except Exception as error:

            print("File saving failed:", error)
            return False

    # --------------------------------------------------
    # OPEN A FILE IN NOTEPAD
    # --------------------------------------------------

    def open_file(self, filename):

        try:

            filepath = self.get_safe_filepath(filename)

            if not os.path.isfile(filepath):
                print("File does not exist:", filepath)
                return False

            subprocess.Popen([
                self.applications["notepad"],
                filepath
            ])

            self.last_launched_application = "notepad"

            print("Opened file in Notepad:", filepath)
            return True

        except Exception as error:

            print("File opening failed:", error)
            return False

    # --------------------------------------------------
    # CREATE A NEW TEXT FILE
    # --------------------------------------------------

    def create_file(self, filename):

        try:

            filepath = self.get_safe_filepath(filename)

            if os.path.exists(filepath):

                print("File already exists:", filepath)
                return False

            with open(filepath, "x", encoding="utf-8") as file:
                file.write("")

            print("New text file created:", filepath)

            return self.open_file(filename)

        except FileExistsError:

            print("File already exists. Creation cancelled.")
            return False

        except Exception as error:

            print("File creation failed:", error)
            return False

    # --------------------------------------------------
    # APPEND TEXT TO AN EXISTING FILE
    # --------------------------------------------------

    def append_text(self, filename, content):

        try:

            filepath = self.get_safe_filepath(filename)

            if not os.path.isfile(filepath):
                print("Cannot append. File does not exist:", filepath)
                return False

            if not isinstance(content, str) or not content:
                print("No text provided.")
                return False

            with open(filepath, "r", encoding="utf-8") as file:
                existing_content = file.read()

            with open(filepath, "a", encoding="utf-8") as file:

                if existing_content and not existing_content.endswith("\n"):
                    file.write("\n")

                file.write(content)

            print("Text appended successfully:", filepath)

            return self.open_file(filename)

        except Exception as error:

            print("Text append failed:", error)
            return False

    # --------------------------------------------------
    # REPLACE TEXT IN AN EXISTING FILE
    # --------------------------------------------------

    def replace_text(self, filename, old_text, new_text):

        try:

            filepath = self.get_safe_filepath(filename)

            if not os.path.isfile(filepath):
                print("File does not exist:", filepath)
                return False

            if not old_text:
                print("Replacement source text cannot be empty.")
                return False

            with open(filepath, "r", encoding="utf-8") as file:
                content = file.read()

            if old_text not in content:
                print("The requested text was not found.")
                return False

            updated_content = content.replace(old_text, new_text)

            with open(filepath, "w", encoding="utf-8") as file:
                file.write(updated_content)

            print("Text replaced successfully:", filepath)

            return self.open_file(filename)

        except Exception as error:

            print("Text replacement failed:", error)
            return False

    # --------------------------------------------------
    # DELETE A FILE WITH EXPLICIT CONFIRMATION
    # --------------------------------------------------

    def delete_file(self, filename):

        try:

            filepath = self.get_safe_filepath(filename)

            if not os.path.isfile(filepath):
                print("File does not exist:", filepath)
                return False

            confirmation = input(
                f"Are you sure you want to permanently delete "
                f"{os.path.basename(filepath)}? "
                f"Type DELETE to confirm: "
            )

            if confirmation.strip() != "DELETE":

                print("Deletion cancelled.")
                return False

            os.remove(filepath)

            if not os.path.exists(filepath):

                print("File deleted successfully:", filepath)
                return True

            print("File deletion could not be verified.")
            return False

        except Exception as error:

            print("File deletion failed:", error)
            return False

    # --------------------------------------------------
    # VERIFY FILE DELETION
    # --------------------------------------------------

    def verify_file_deleted(self, filename):

        try:

            filepath = self.get_safe_filepath(filename)

            if not os.path.exists(filepath):

                print("FILE DELETION VERIFICATION SUCCESS:", filepath)
                return True

            print("FILE DELETION VERIFICATION FAILED:", filepath)
            return False

        except Exception as error:

            print("Deletion verification failed:", error)
            return False

    # --------------------------------------------------
    # CLOSE ACTIVE APPLICATION
    # --------------------------------------------------

    def close_active_application(self):

        application = self.last_launched_application

        if application is None:

            print("No application launched by the controller is recorded.")
            return False

        user32 = ctypes.windll.user32

        matching_windows = []

        def enum_callback(hwnd, lparam):

            if not user32.IsWindowVisible(hwnd):
                return True

            title_buffer = ctypes.create_unicode_buffer(512)
            class_buffer = ctypes.create_unicode_buffer(256)

            user32.GetWindowTextW(
                hwnd,
                title_buffer,
                len(title_buffer)
            )

            user32.GetClassNameW(
                hwnd,
                class_buffer,
                len(class_buffer)
            )

            title = title_buffer.value
            window_class = class_buffer.value

            if not title:
                return True

            process_id = ctypes.c_ulong()

            user32.GetWindowThreadProcessId(
                hwnd,
                ctypes.byref(process_id)
            )

            try:

                process_name = psutil.Process(
                    process_id.value
                ).name().lower()

            except (psutil.NoSuchProcess, psutil.AccessDenied):
                return True

            is_match = False

            if application == "notepad":

                is_match = process_name == "notepad.exe"

            elif application == "calculator":

                is_match = (
                    process_name in (
                        "calculatorapp.exe",
                        "calculator.exe"
                    )
                    or (
                        window_class == "ApplicationFrameWindow"
                        and "calculator" in title.lower()
                    )
                )

            elif application == "file_explorer":

                is_match = (
                    process_name == "explorer.exe"
                    and window_class in (
                        "CabinetWClass",
                        "ExploreWClass"
                    )
                )

            if is_match:
                matching_windows.append(hwnd)

            return True

        callback_type = ctypes.WINFUNCTYPE(
            ctypes.c_bool,
            ctypes.c_void_p,
            ctypes.c_void_p
        )

        callback = callback_type(enum_callback)

        user32.EnumWindows(callback, 0)

        if not matching_windows:

            print(f"No open window found for {application}.")
            return False

        hwnd = matching_windows[0]

        WM_CLOSE = 0x0010

        result = user32.PostMessageW(
            hwnd,
            WM_CLOSE,
            0,
            0
        )

        if result:

            print(f"Close request sent to {application}.")

            self.last_launched_application = None

            return True

        print("Could not send the close request.")
        return False
