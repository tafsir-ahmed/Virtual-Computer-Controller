
import re


class GoalManager:

    def __init__(self):
        self.current_goal = None

    def process_goal(self, user_input):

        original_input = user_input.strip()
        text = original_input.lower()

        self.current_goal = None

        # 1. Delete an existing text file
        match = re.fullmatch(
            r"delete\s+(?:the\s+)?(?:file\s+)?(.+)",
            original_input,
            re.IGNORECASE
        )

        if match and text.endswith(".txt"):
            self.current_goal = {
                "application": "notepad",
                "action": "delete_file",
                "filename": match.group(1).strip().strip('"')
            }

        # 2. Replace text in an existing file
        if self.current_goal is None:
            match = re.fullmatch(
                r"replace\s+(.+?)\s+with\s+(.+?)\s+in\s+(.+?\.txt)",
                original_input,
                re.IGNORECASE
            )

            if match:
                self.current_goal = {
                    "application": "notepad",
                    "action": "replace_text",
                    "old_text": match.group(1).strip(),
                    "new_text": match.group(2).strip(),
                    "filename": match.group(3).strip().strip('"')
                }

        # 3. Append text to an existing file
        if self.current_goal is None:
            match = re.fullmatch(
                r"(?:append|add)\s+(.+?)\s+to\s+(.+?\.txt)",
                original_input,
                re.IGNORECASE
            )

            if match:
                self.current_goal = {
                    "application": "notepad",
                    "action": "append_text",
                    "content": match.group(1).strip(),
                    "filename": match.group(2).strip().strip('"')
                }

        # 4. Create a new text file
        if self.current_goal is None:
            match = re.fullmatch(
                r"(?:create|make)\s+(?:a\s+)?(?:new\s+)?"
                r"(?:notepad\s+)?(?:text\s+)?file\s+"
                r"(?:called|named)\s+(.+)",
                original_input,
                re.IGNORECASE
            )

            if match:
                self.current_goal = {
                    "application": "notepad",
                    "action": "create_file",
                    "filename": match.group(1).strip().strip('"')
                }

        # 5. Open an existing text file in Notepad
        if self.current_goal is None:
            match = re.fullmatch(
                r"open\s+(?:the\s+)?(?:file\s+)?(.+?\.txt)"
                r"\s+in\s+notepad",
                original_input,
                re.IGNORECASE
            )

            if match:
                self.current_goal = {
                    "application": "notepad",
                    "action": "open_file",
                    "filename": match.group(1).strip().strip('"')
                }

        # 6. Write text in Notepad, optionally saving it
        if self.current_goal is None and "notepad" in text and (
            "write" in text or "type" in text
        ):

            match = re.search(
                r"(?:write|type)\s+(.+?)\s+in\s+notepad"
                r"(?:\s+and\s+save\s+as\s+(.+))?$",
                original_input,
                re.IGNORECASE
            )

            if match:
                content = match.group(1).strip()
                filename = match.group(2)

                if filename:
                    filename = filename.strip().strip('"')

                self.current_goal = {
                    "application": "notepad",
                    "action": "write_text",
                    "content": content,
                    "filename": filename
                }

        # 7. Save the current Notepad document
        if self.current_goal is None and "save" in text:

            match = re.search(
                r"save\s+(?:the\s+)?(?:notepad\s+)?"
                r"(?:document\s+)?as\s+(.+)$",
                original_input,
                re.IGNORECASE
            )

            if match:
                self.current_goal = {
                    "application": "notepad",
                    "action": "save_file",
                    "filename": match.group(1).strip().strip('"')
                }

        # 8. Open Calculator
        if self.current_goal is None and "calculator" in text and (
            "open" in text or text == "calculator"
        ):
            self.current_goal = {
                "application": "calculator",
                "action": "open"
            }

        # 9. Open Notepad
        if self.current_goal is None and "notepad" in text and (
            "open" in text or text == "notepad"
        ):
            self.current_goal = {
                "application": "notepad",
                "action": "open"
            }

        # 10. Open File Explorer
        if self.current_goal is None and (
            "file explorer" in text and "open" in text
        ):
            self.current_goal = {
                "application": "file_explorer",
                "action": "open"
            }

        return self.current_goal
