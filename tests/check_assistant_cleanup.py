
from unittest.mock import patch

from core.command_processor import CommandProcessor
from tools.workstation_manager import WorkstationManager


def main():

    processor = CommandProcessor()

    print("\nTEST 1: Cleanup without pending actions")

    assert processor.cleanup() is True

    print("Cleanup completed successfully.")

    print("\nTEST 2: Clear pending confirmation")

    print(processor.process("lock my computer"))

    assert processor.confirmation_manager.has_pending_action()

    assert processor.cleanup() is True

    assert not processor.confirmation_manager.has_pending_action()

    print("Pending confirmation cleared.")

    print("\nTEST 3: Cancel scheduled shutdown on cleanup")

    with patch("threading.Timer") as timer, \
         patch("subprocess.run") as execute:

        processor.workstation = WorkstationManager(
            simulation_mode=False
        )

        result = processor.workstation.schedule_shutdown(
            confirmed=True
        )

        assert result["success"] is True

        token = processor.workstation._pending_token

        assert processor.cleanup() is True

        timer.return_value.cancel.assert_called_once()

        assert processor.workstation.get_pending_action() is None

        processor.workstation._execute_power_action(
            "shutdown_workstation",
            token
        )

        execute.assert_not_called()

        print("Scheduled shutdown cancelled.")

    print("\nTEST 4: Cancel scheduled restart on cleanup")

    with patch("threading.Timer") as timer, \
         patch("subprocess.run") as execute:

        processor.workstation = WorkstationManager(
            simulation_mode=False
        )

        result = processor.workstation.schedule_restart(
            confirmed=True
        )

        assert result["success"] is True

        assert processor.cleanup() is True

        timer.return_value.cancel.assert_called_once()

        assert processor.workstation.get_pending_action() is None

        execute.assert_not_called()

        print("Scheduled restart cancelled.")

    print("\nTEST 5: Repeated cleanup")

    assert processor.cleanup() is True
    assert processor.cleanup() is True

    print("Repeated cleanup handled successfully.")

    print("\nTEST 6: Cleanup failure handling")


    print("\nTEST 6: Fail-safe cleanup")

    with patch("threading.Timer") as timer, \
         patch("subprocess.run") as execute:

        processor.workstation = WorkstationManager(
            simulation_mode=False
        )

        assert processor.workstation.schedule_shutdown(
            confirmed=True
        )["success"]

        token = processor.workstation._pending_token

        timer.return_value.cancel.side_effect = RuntimeError(
            "Simulated cancellation failure"
        )

        assert processor.cleanup() is True

        assert processor.workstation.get_pending_action() is None

        processor.workstation._execute_power_action(
            "shutdown_workstation",
            token
        )

        execute.assert_not_called()

        print("Fail-safe cleanup completed successfully.")
    print("\nAll assistant cleanup tests passed.")


if __name__ == "__main__":
    main()
