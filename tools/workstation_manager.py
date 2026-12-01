import ctypes
import platform
import subprocess
import threading


class WorkstationManager:


    def __init__(self, simulation_mode=True):

        if type(simulation_mode) is not bool:
            raise TypeError("Simulation mode must be a boolean.")

        self.simulation_mode = simulation_mode
        self.operating_system = platform.system()

        self._pending_timer = None
        self._pending_action = None
        self._pending_token = None
        self._action_lock = threading.Lock()


    def is_supported(self):
        return self.operating_system == "Windows"

    def is_simulation_mode(self):
        return self.simulation_mode

    def get_workstation_information(self):
        return {
            "operating_system": self.operating_system,
            "supported": self.is_supported(),
            "simulation_mode": self.simulation_mode
        }


    def lock_workstation(self, confirmed=False):

        action = "lock_workstation"

        if not self.is_supported():
            return self.create_result(
                False,
                action,
                "Workstation locking is not supported on this operating system."
            )

        if confirmed is not True:
            return self.create_result(
                False,
                action,
                "Workstation locking requires confirmation."
            )

        if self.simulation_mode:
            return self.create_result(
                True,
                action,
                "Simulation: Workstation would be locked."
            )

        try:
            user32 = ctypes.WinDLL(
                "user32",
                use_last_error=True
            )

            lock = user32.LockWorkStation
            lock.argtypes = []
            lock.restype = ctypes.c_int

            if not lock():
                raise ctypes.WinError(ctypes.get_last_error())

            return self.create_result(
                True,
                action,
                "Workstation lock requested successfully."
            )

        except Exception as error:
            print(f"Workstation lock error: {error}")

            return self.create_result(
                False,
                action,
                "Unable to lock the workstation."
            )



    def schedule_shutdown(self, confirmed=False, delay=60):

        return self._schedule_power_action(
            "shutdown_workstation",
            confirmed,
            delay
        )

    def schedule_restart(self, confirmed=False, delay=60):

        return self._schedule_power_action(
            "restart_workstation",
            confirmed,
            delay
        )

    def _schedule_power_action(self, action, confirmed, delay):

        action_names = {
            "shutdown_workstation": "Shutdown",
            "restart_workstation": "Restart"
        }

        if action not in action_names:
            return self.create_result(
                False, action,
                "Invalid workstation operation."
            )

        name = action_names[action]

        if not self.is_supported():
            return self.create_result(
                False, action,
                f"{name} is not supported on this operating system."
            )

        if confirmed is not True:
            return self.create_result(
                False, action,
                f"Workstation {name.lower()} requires confirmation."
            )

        if type(delay) is not int or not 30 <= delay <= 300:
            return self.create_result(
                False, action,
                f"{name} delay must be between 30 and 300 seconds."
            )

        with self._action_lock:

            if self._pending_action is not None:
                return self.create_result(
                    False, action,
                    "Another workstation operation is already scheduled."
                )

            if self.simulation_mode:
                return self.create_result(
                    True, action,
                    f"Simulation: {name} would be scheduled in {delay} seconds."
                )

            try:
                token = object()

                timer = threading.Timer(
                    delay,
                    self._execute_power_action,
                    args=(action, token)
                )

                timer.daemon = True

                self._pending_timer = timer
                self._pending_action = action
                self._pending_token = token

                timer.start()

                return self.create_result(
                    True, action,
                    f"{name} scheduled in {delay} seconds."
                )

            except Exception as error:

                self._pending_timer = None
                self._pending_action = None
                self._pending_token = None

                print(f"{name} scheduling error: {error}")

                return self.create_result(
                    False, action,
                    f"Unable to schedule {name.lower()}."
                )

    def _execute_power_action(self, action, token):

        commands = {
            "shutdown_workstation": [
                "shutdown.exe", "/s", "/t", "0"
            ],
            "restart_workstation": [
                "shutdown.exe", "/r", "/t", "0"
            ]
        }

        with self._action_lock:

            if self._pending_action != action:
                return

            if self._pending_token is not token:
                return

            try:
                if self.simulation_mode:
                    return

                if action not in commands:
                    return

                subprocess.run(
                    commands[action],
                    check=True,
                    capture_output=True,
                    text=True,
                    timeout=10
                )

                print(f"Windows {action} requested successfully.")

            except Exception as error:

                print(f"Power operation error: {error}")

            finally:

                self._pending_timer = None
                self._pending_action = None
                self._pending_token = None



    def cancel_power_action(self):

        action = "cancel_power_action"

        if not self.is_supported():
            return self.create_result(
                False,
                action,
                "Power operation cancellation is not supported."
            )

        with self._action_lock:

            if self._pending_action is None:
                return self.create_result(
                    False,
                    action,
                    "No workstation power operation is scheduled."
                )

            pending_action = self._pending_action
            timer = self._pending_timer

            action_names = {
                "shutdown_workstation": "Shutdown",
                "restart_workstation": "Restart"
            }

            name = action_names.get(
                pending_action,
                "Power operation"
            )

            # Invalidate the operation before cancelling the timer.

            self._pending_token = None
            self._pending_action = None
            self._pending_timer = None

            try:

                if timer is not None:
                    timer.cancel()

            except Exception as error:

                print(f"Power timer cancellation warning: {error}")

                return self.create_result(
                    True,
                    action,
                    f"{name} invalidated successfully. "
                    "Timer cleanup encountered a warning."
                )

            return self.create_result(
                True,
                action,
                f"{name} cancelled successfully."
            )


    def get_pending_action(self):

        with self._action_lock:
            return self._pending_action


    def sleep_workstation(self, confirmed=False):

        action = "sleep_workstation"

        if not self.is_supported():
            return self.create_result(
                False,
                action,
                "Sleep is not supported on this operating system."
            )

        if confirmed is not True:
            return self.create_result(
                False,
                action,
                "Workstation sleep requires confirmation."
            )

        if self.simulation_mode:
            return self.create_result(
                True,
                action,
                "Simulation: Workstation would enter sleep mode."
            )

        try:
            power_profile = ctypes.WinDLL(
                "PowrProf",
                use_last_error=True
            )

            suspend = power_profile.SetSuspendState

            suspend.argtypes = [
                ctypes.c_ubyte,
                ctypes.c_ubyte,
                ctypes.c_ubyte
            ]

            suspend.restype = ctypes.c_ubyte

            if not suspend(0, 0, 0):
                raise ctypes.WinError(
                    ctypes.get_last_error()
                )

            return self.create_result(
                True,
                action,
                "Workstation sleep operation completed successfully."
            )

        except Exception as error:
            print(f"Workstation sleep error: {error}")

            return self.create_result(
                False,
                action,
                "Unable to put the workstation to sleep."
            )


    def create_result(self, success, action, message):
        return {
            "success": success,
            "action": action,
            "message": message,
            "simulated": self.simulation_mode
        }
