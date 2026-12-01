import re
from tools.audio_manager import AudioManager
from tools.system_tools import SystemTools
from tools.system_monitor import SystemMonitor
from tools.process_monitor import ProcessMonitor
from tools.application_manager import ApplicationManager
from tools.web_tools import WebTools
from core.response_formatter import ResponseFormatter
from core.confirmation_manager import ConfirmationManager
import os
from pathlib import Path
from tools.screenshot_manager import ScreenshotManager
from tools.workstation_manager import WorkstationManager
from config.settings import (
    WORKSTATION_SIMULATION_MODE,
    WORKSTATION_POWER_DELAY
)


class CommandProcessor:

    def __init__(
            self):

        self.system = SystemTools()
        self.audio = AudioManager()
        self.monitor = SystemMonitor()
        self.process_monitor = ProcessMonitor()
        self.formatter = ResponseFormatter()
        self.screenshot = ScreenshotManager()
        self.web = WebTools()
        self.application_manager = ApplicationManager()
        self.confirmation_manager = ConfirmationManager(
            timeout=30
        )
        self.workstation = WorkstationManager(
            simulation_mode=WORKSTATION_SIMULATION_MODE
        )

    def process(self, command):
        original_command = command.strip()
        command = command.lower().strip()


        if command in [
            "cancel shutdown",
            "cancel restart",
            "cancel power operation"
        ]:

            self.confirmation_manager.cancel()

            result = self.workstation.cancel_power_action()

            return self.format_workstation_response(result)


        # Confirmation handling

        if command in [
            "confirm",
            "yes proceed",
            "yes, proceed",
            "confirm action"
        ]:

            action = self.confirmation_manager.confirm()

            if action is None:
                return (
                    "Sir, there is no active action "
                    "awaiting confirmation."
                )

            return self.execute_confirmed_action(action)

        # Cancellation handling

        if command in [
            "no",
            "cancel",
            "cancel action",
            "do not proceed"
        ]:

            if self.confirmation_manager.cancel():
                return "Action cancelled, sir."

            return "Sir, there is no pending action."

        # Cancel pending actions when a new command arrives

        if self.confirmation_manager.has_pending_action():

            self.confirmation_manager.clear()

            return (
                "Sir, the previous action has been cancelled. "
                "Please repeat your new command."
            )

        #workstation control
        workstation_response = self.process_workstation_command(
            command
        )

        if workstation_response is not None:
            return workstation_response

        #screenshot control

        screenshot_response = self.process_screenshot_command(
            command
        )

        if screenshot_response is not None:
            return screenshot_response


        audio_response = self.process_audio_command(command)

        if audio_response is not None:
            return audio_response

        # Website control

        if command.startswith("search google for "):
            query = original_command[
                len("search google for "):
            ].strip()

            return self.web.search_google(query)

        elif command.startswith("search youtube for "):
            query = original_command[
                len("search youtube for "):
            ].strip()

            return self.web.search_youtube(query)

        elif command.startswith("search the web for "):
            query = original_command[
                len("search the web for "):
            ].strip()

            return self.web.search_google(query)

        elif command.startswith("open "):
            target = original_command[5:].strip()

            if self.application_manager.resolve_application(target):
                return self.application_manager.open_application(target)

            if self.web.resolve_website(target):
                return self.web.open_website(target)

            if self.web.validate_url(target):
                return self.web.open_url(target)

            return (
                f"Sir, {target} is not a registered "
                "application or website, or a valid URL."
            )

        # Application closing

        elif command.startswith("close "):

            application_name = command[6:].strip()

            application = (
                self.application_manager.resolve_application(
                    application_name
                )
            )

            if application is None:
                return (
                    f"Sir, {application_name} is not "
                    "registered in my application registry."
                )

            if application["name"] in [
                "File Explorer",
                "Task Manager"
            ]:
                return (
                    f"Sir, {application['name']} is protected "
                    "from application closing."
                )

            windows = (
                self.application_manager.get_application_windows(
                    application_name
                )
            )

            if not windows:
                return (
                    f"Sir, no matching visible windows were "
                    f"found for {application['name']}."
                )

            self.confirmation_manager.request_confirmation(
                "close_application",
                {"application_name": application_name,
                 "windows": windows}
            )

            return (
                f"Sir, closing {application['name']} "
                "may affect unsaved work. "
                "Say confirm or cancel."
            )

        elif command.startswith("restart "):

            application_name = command[8:].strip()

            application = (
                self.application_manager.resolve_application(
                    application_name
                )
            )

            if application is None:
                return (
                    f"Sir, {application_name} is not "
                    "registered in my application registry."
                )

            if application["name"] in [
                "File Explorer",
                "Task Manager"
            ]:
                return (
                    f"Sir, {application['name']} is protected "
                    "from application restart."
                )

            windows = (
                self.application_manager.get_application_windows(
                    application_name
                )
            )

            if not windows:
                return (
                    f"Sir, no matching visible windows were "
                    f"found for {application['name']}."
                )

            self.confirmation_manager.request_confirmation(
                "restart_application",
                {
                    "application_name": application_name,
                    "windows": windows
                }
            )

            return (
                f"Sir, restarting {application['name']} "
                "may affect unsaved work. "
                "Say confirm or cancel."
            )

        # Running application listing

        elif command in [
            "running applications",
            "list running applications",
            "which applications are running",
            "show running applications"
        ]:

            applications = (
                self.application_manager.get_running_applications()
            )

            if not applications:
                return (
                    "Sir, no registered applications "
                    "are currently running."
                )

            names = ", ".join(
                application["name"]
                for application in applications
            )

            return (
                f"Sir, the following registered applications "
                f"are running: {names}."
            )

        # Individual application status

        elif command.startswith("is ") and command.endswith(
            " running"
        ):

            application_name = command[3:-8].strip()

            running = (
                self.application_manager.is_application_running(
                    application_name
                )
            )

            if running is None:
                return "Sir, this application is not registered."

            if running:
                return (
                    f"Yes sir, {application_name} "
                    "is currently running."
                )

            return (
                f"No sir, {application_name} "
                "is not currently running."
            )

        # Process monitoring

        elif any(phrase in command for phrase in [
            "top memory processes",
            "top ram processes",
            "memory consuming processes",
            "using the most memory",
            "using the most ram"
        ]):

            processes = (
                self.process_monitor.get_top_memory_processes()
            )

            return self.formatter.format_memory_processes(
                processes
            )

        elif any(phrase in command for phrase in [
            "top cpu processes",
            "cpu consuming processes",
            "using the most cpu"
        ]):

            processes = (
                self.process_monitor.get_top_cpu_processes()
            )

            return self.formatter.format_cpu_processes(
                processes
            )

        elif any(phrase in command for phrase in [
            "running processes",
            "process count",
            "how many processes"
        ]):

            count = (
                self.process_monitor.get_running_process_count()
            )

            return self.formatter.format_process_count(count)

        # Date and time

        elif "time" in command:
            return self.system.get_time()

        elif "date" in command:
            return self.system.get_date()

        # System monitoring

        elif "cpu" in command:
            return self.monitor.get_cpu_usage()

        elif "ram" in command or "memory" in command:
            return self.monitor.get_memory_usage()

        elif "battery" in command:
            return self.monitor.get_battery_status()

        elif "disk" in command or "storage" in command:
            return self.monitor.get_disk_usage()

        elif "system information" in command:
            return self.monitor.get_system_information()

        # Fallback response

        else:
            return (
                "I'm sorry sir. "
                "I don't understand that command yet."
            )

    def execute_confirmed_action(self, action):

        action_name = action["action"]
        parameters = action["parameters"]

        if action_name == "close_application":

            return self.application_manager.close_application(
                application_name=parameters["application_name"],
                confirmed=True,
                windows=parameters["windows"]
            )

        elif action_name == "restart_application":

            return self.application_manager.restart_application(
                application_name=parameters["application_name"],
                confirmed=True,
                windows=parameters["windows"]
            )


        elif action_name == "lock_workstation":

            result = self.workstation.lock_workstation(
                confirmed=True
            )

            return self.format_workstation_response(result)

        elif action_name == "sleep_workstation":

            result = self.workstation.sleep_workstation(
                confirmed=True
            )

            return self.format_workstation_response(result)

        elif action_name == "shutdown_workstation":

            result = self.workstation.schedule_shutdown(
                confirmed=True,
                delay=WORKSTATION_POWER_DELAY
            )

            return self.format_workstation_response(result)

        elif action_name == "restart_workstation":

            result = self.workstation.schedule_restart(
                confirmed=True,
                delay=WORKSTATION_POWER_DELAY
            )

            return self.format_workstation_response(result)


        return "Sir, this action is not supported."



    def process_audio_command(self, command):

        if command in [
            "current volume",
            "what is the current volume",
            "check volume"
        ]:

            volume = self.audio.get_volume()

            if volume is None:
                return "Sir, I was unable to retrieve the system volume."

            return f"Sir, the current system volume is {volume} percent."

        elif command == "mute volume":

            if self.audio.mute():
                return "System audio muted, sir."

            return "Sir, I was unable to mute the system audio."

        elif command == "unmute volume":

            if self.audio.unmute():
                return "System audio unmuted, sir."

            return "Sir, I was unable to unmute the system audio."

        elif command == "increase volume":

            if self.audio.increase_volume():
                return self.get_volume_response()

            return "Sir, I was unable to increase the volume."

        elif command == "decrease volume":

            if self.audio.decrease_volume():
                return self.get_volume_response()

            return "Sir, I was unable to decrease the volume."

        elif command == "set volume to maximum":

            if self.audio.set_volume(100):
                return self.get_volume_response()

            return "Sir, I was unable to set the volume."

        elif command == "set volume to minimum":

            if self.audio.set_volume(0):
                return self.get_volume_response()

            return "Sir, I was unable to set the volume."

        elif command.startswith("set volume to "):

            match = re.fullmatch(
                r"set volume to (\d{1,3})(?:\s*percent|\s*%)?",
                command
            )

            if match is None:
                return "Sir, please provide a valid volume percentage."

            percentage = int(match.group(1))

            if not 0 <= percentage <= 100:
                return "Sir, volume must be between 0 and 100 percent."

            if self.audio.set_volume(percentage):
                return self.get_volume_response()

            return "Sir, I was unable to set the volume."

        elif command in [
            "is audio muted",
            "is volume muted"
        ]:

            muted = self.audio.is_muted()

            if muted is None:
                return "Sir, I was unable to retrieve the mute status."

            if muted:
                return "Yes sir, system audio is currently muted."

            return "No sir, system audio is not muted."

        return None

    def get_volume_response(self):

        volume = self.audio.get_volume()

        if volume is None:
            return (
                "Sir, the volume adjustment was requested, "
                "but I could not verify the current level."
            )

        return f"System volume is now {volume} percent, sir."

    def process_screenshot_command(self, command):

        if command in [
            "take a screenshot",
            "take screenshot",
            "capture full screen",
            "capture screenshot"
        ]:

            result = self.screenshot.capture_full_screen()

            return self.format_screenshot_response(result)

        elif command.startswith("capture monitor "):

            match = re.fullmatch(
                r"capture monitor (\d{1,3})",
                command
            )

            if match is None:
                return "Sir, please provide a valid monitor number."

            monitor_index = int(match.group(1))

            result = self.screenshot.capture_monitor(
                monitor_index
            )

            return self.format_screenshot_response(result)

        elif command in [
            "how many monitors",
            "monitor count"
        ]:

            count = self.screenshot.get_monitor_count()

            if count is None:
                return "Sir, I was unable to detect the monitors."

            return f"Sir, there are {count} physical monitors detected."

        elif command == "monitor information":

            monitors = self.screenshot.get_monitors()

            if monitors is None:
                return "Sir, monitor information is unavailable."

            information = []

            for monitor in monitors:

                if monitor["index"] == 0:
                    continue

                information.append(
                    f"Monitor {monitor['index']} has a "
                    f"resolution of {monitor['width']} "
                    f"by {monitor['height']} pixels."
                )

            if not information:
                return "Sir, no physical monitors were detected."

            return "Sir, " + " ".join(information)

        elif command in [
            "how many screenshots",
            "screenshot count"
        ]:

            count = self.screenshot.get_screenshot_count()

            if count is None:
                return "Sir, I was unable to count the screenshots."

            return f"Sir, there are {count} saved screenshots."

        elif command == "screenshot storage":

            storage = self.screenshot.get_storage_usage()

            if storage is None:
                return "Sir, screenshot storage information is unavailable."

            return (
                f"Sir, {storage['screenshot_count']} screenshots "
                f"are occupying {storage['total_mb']} megabytes "
                "of storage."
            )

        elif command == "latest screenshot":

            screenshot = self.screenshot.get_latest_screenshot()

            if screenshot is None:
                return "Sir, no latest screenshot is available."

            return (
                "Sir, the latest screenshot is "
                f"{screenshot['filename']}."
            )

        elif command == "open screenshot folder":

            try:

                directory = Path(
                    self.screenshot.get_screenshot_directory()
                )

                directory.mkdir(
                    parents=True,
                    exist_ok=True
                )

                os.startfile(str(directory))

                return "Opening the screenshot folder, sir."

            except Exception as error:

                print(f"Screenshot folder error: {error}")

                return "Sir, I was unable to open the screenshot folder."

        elif command == "open latest screenshot":

            screenshot = self.screenshot.get_latest_screenshot()

            if screenshot is None:
                return "Sir, no latest screenshot is available."

            try:

                os.startfile(screenshot["filepath"])

                return "Opening the latest screenshot, sir."

            except Exception as error:

                print(f"Screenshot opening error: {error}")

                return "Sir, I was unable to open the screenshot."

        return None

    def format_screenshot_response(self, result):

        if not result["success"]:

            print(f"Screenshot error: {result['error']}")

            return (
                "Sir, screenshot capture failed. "
                f"{result['error']}"
            )

        if result["monitor_index"] == 0:

            target = "full screen"

        else:

            target = f"monitor {result['monitor_index']}"

        return (
            f"Sir, I have successfully captured {target} "
            f"at {result['width']} by {result['height']} "
            "pixels and saved the screenshot."
        )


    def process_workstation_command(self, command):

        commands = {
            "lock my computer": "lock_workstation",
            "lock workstation": "lock_workstation",

            "put my computer to sleep": "sleep_workstation",
            "sleep workstation": "sleep_workstation",

            "shut down my computer": "shutdown_workstation",
            "shutdown my computer": "shutdown_workstation",

            "restart my computer": "restart_workstation",
            "restart workstation": "restart_workstation"
        }

        if command in commands:

            action = commands[command]

            if not self.workstation.is_supported():
                return (
                    "Sir, workstation control is not supported "
                    "on this operating system."
                )

            if self.workstation.get_pending_action() is not None:
                return (
                    "Sir, another power operation is scheduled. "
                    "Please cancel it first."
                )

            messages = {
                "lock_workstation":
                    "Sir, locking your computer requires confirmation.",

                "sleep_workstation":
                    "Sir, putting your computer to sleep may "
                    "interrupt running tasks.",

                "shutdown_workstation":
                    "Sir, shutting down your computer may "
                    "affect unsaved work.",

                "restart_workstation":
                    "Sir, restarting your computer may "
                    "affect unsaved work."
            }

            self.confirmation_manager.request_confirmation(
                action,
                {}
            )

            return messages[action] + " Say confirm or cancel."

        elif command == "workstation status":

            information = (
                self.workstation.get_workstation_information()
            )

            mode = (
                "simulation"
                if information["simulation_mode"]
                else "live execution"
            )

            pending = self.workstation.get_pending_action()

            if pending is None:
                pending = "no scheduled power operations"
            else:
                pending = pending.replace("_", " ")

            return (
                f"Sir, workstation control is running in "
                f"{mode} mode, with {pending}."
            )

        return None


    def format_workstation_response(self, result):

        if not result["success"]:
            return f"Sir, {result['message']}"

        if result["simulated"]:
            return f"Sir, {result['message']}"

        if result["action"] in [
            "shutdown_workstation",
            "restart_workstation"
        ]:

            return (
                f"Sir, {result['message']} "
                "You can cancel the operation before "
                "the countdown expires."
            )

        return f"Sir, {result['message']}"


    def cleanup(self):

        self.confirmation_manager.clear()

        if self.workstation.get_pending_action() is not None:

            result = self.workstation.cancel_power_action()

            print(f"Workstation cleanup: {result['message']}")

            return result["success"]

        return True
