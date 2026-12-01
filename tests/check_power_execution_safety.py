
import subprocess

from unittest.mock import patch

from tools.workstation_manager import WorkstationManager


def main():

    with patch("threading.Timer") as timer, \
         patch("subprocess.run") as execute:

        manager = WorkstationManager(
            simulation_mode=False
        )

        print("\nTEST 1: Shutdown execution failure")

        execute.side_effect = subprocess.CalledProcessError(
            1,
            "shutdown.exe"
        )

        assert manager.schedule_shutdown(
            confirmed=True
        )["success"]

        manager._execute_power_action(
            "shutdown_workstation",
            manager._pending_token
        )

        assert manager.get_pending_action() is None
        assert manager._pending_timer is None
        assert manager._pending_token is None

        print("Pending state cleared after shutdown failure.")

        print("\nTEST 2: Restart execution failure")

        assert manager.schedule_restart(
            confirmed=True
        )["success"]

        manager._execute_power_action(
            "restart_workstation",
            manager._pending_token
        )

        assert manager.get_pending_action() is None
        assert manager._pending_timer is None
        assert manager._pending_token is None

        print("Pending state cleared after restart failure.")

        print("\nTEST 3: Execution timeout")

        execute.side_effect = subprocess.TimeoutExpired(
            "shutdown.exe",
            10
        )

        assert manager.schedule_shutdown(
            confirmed=True
        )["success"]

        manager._execute_power_action(
            "shutdown_workstation",
            manager._pending_token
        )

        assert manager.get_pending_action() is None
        assert manager._pending_timer is None
        assert manager._pending_token is None

        print("Execution timeout handled successfully.")

        print("\nTEST 4: Timer startup failure")

        timer.return_value.start.side_effect = RuntimeError(
            "Simulated timer startup failure"
        )

        result = manager.schedule_shutdown(
            confirmed=True
        )

        assert result["success"] is False
        assert manager.get_pending_action() is None
        assert manager._pending_timer is None
        assert manager._pending_token is None

        timer.return_value.start.side_effect = None

        print("Timer startup failure handled successfully.")

        print("\nTEST 5: Recovery after execution failure")

        execute.side_effect = None
        execute.reset_mock()

        assert manager.schedule_restart(
            confirmed=True
        )["success"]

        manager._execute_power_action(
            "restart_workstation",
            manager._pending_token
        )

        execute.assert_called_once_with(
            ["shutdown.exe", "/r", "/t", "0"],
            check=True,
            capture_output=True,
            text=True,
            timeout=10
        )

        assert manager.get_pending_action() is None

        print("Recovery successful.")

        print("\nTEST 6: Cancellation before execution")

        execute.reset_mock()

        assert manager.schedule_shutdown(
            confirmed=True
        )["success"]

        token = manager._pending_token

        assert manager.cancel_power_action()["success"]

        manager._execute_power_action(
            "shutdown_workstation",
            token
        )

        execute.assert_not_called()

        assert manager.get_pending_action() is None

        print("Cancelled operation prevented from executing.")

        print("\nTEST 7: Cancellation after dispatch")

        execute.reset_mock()

        assert manager.schedule_shutdown(
            confirmed=True
        )["success"]

        manager._execute_power_action(
            "shutdown_workstation",
            manager._pending_token
        )

        result = manager.cancel_power_action()

        assert result["success"] is False

        execute.assert_called_once()

        print("Dispatched operation was not falsely cancelled.")

        print("\nTEST 8: Duplicate callback protection")

        execute.reset_mock()

        assert manager.schedule_restart(
            confirmed=True
        )["success"]

        token = manager._pending_token

        manager._execute_power_action(
            "restart_workstation",
            token
        )

        manager._execute_power_action(
            "restart_workstation",
            token
        )

        execute.assert_called_once()

        print("Duplicate callback execution prevented.")

    print("\nAll power execution safety tests passed.")


if __name__ == "__main__":
    main()
