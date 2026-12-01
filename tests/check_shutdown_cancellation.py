
from pprint import pprint
from unittest.mock import patch

from tools.workstation_manager import WorkstationManager


def main():

    workstation = WorkstationManager()

    print("\nTEST 1: Cancel without pending operation")

    result = workstation.cancel_power_action()
    pprint(result)
    assert result["success"] is False

    print("\nTEST 2: Unsupported operating system")

    with patch("platform.system", return_value="Linux"):

        unsupported = WorkstationManager()

        result = unsupported.cancel_power_action()
        pprint(result)
        assert result["success"] is False

    print("\nTEST 3: Cancel scheduled shutdown")

    with patch("threading.Timer") as timer:
        with patch("subprocess.run") as execute:

            live = WorkstationManager(
                simulation_mode=False
            )

            scheduled = live.schedule_shutdown(
                confirmed=True
            )

            assert scheduled["success"] is True

            old_token = live._pending_token

            result = live.cancel_power_action()
            pprint(result)

            assert result["success"] is True

            timer.return_value.cancel.assert_called_once()

            assert live.get_pending_action() is None
            assert live._pending_timer is None
            assert live._pending_token is None

            execute.assert_not_called()

            print("\nTEST 4: Cancelled callback protection")

            live._execute_power_action(
                "shutdown_workstation",
                old_token
            )

            execute.assert_not_called()

            print("Cancelled callback rejected.")

            print("\nTEST 5: Duplicate cancellation")

            result = live.cancel_power_action()
            pprint(result)

            assert result["success"] is False

            print("\nTEST 6: Reschedule after cancellation")

            result = live.schedule_shutdown(
                confirmed=True
            )

            pprint(result)

            assert result["success"] is True

            new_token = live._pending_token

            assert new_token is not old_token

            print("\nTEST 7: Stale callback protection")

            live._execute_power_action(
                "shutdown_workstation",
                old_token
            )

            execute.assert_not_called()

            assert live.get_pending_action() == \
                "shutdown_workstation"

            assert live._pending_token is new_token

            print("Old callback rejected.")
            print("New scheduled operation remains active.")

            live.cancel_power_action()

    print("\nTEST 8: Cancel scheduled restart")

    with patch("threading.Timer") as timer:
        with patch("subprocess.run") as execute:

            live = WorkstationManager(
                simulation_mode=False
            )

            scheduled = live.schedule_restart(
                confirmed=True
            )

            assert scheduled["success"] is True

            result = live.cancel_power_action()
            pprint(result)

            assert result["success"] is True

            timer.return_value.cancel.assert_called_once()

            assert live.get_pending_action() is None
            assert live._pending_token is None

            execute.assert_not_called()


    print("\nTEST 9: Fail-safe cancellation")

    with patch("threading.Timer") as timer, \
         patch("subprocess.run") as execute:

        manager = WorkstationManager(
            simulation_mode=False
        )

        assert manager.schedule_shutdown(
            confirmed=True
        )["success"]

        token = manager._pending_token

        timer.return_value.cancel.side_effect = RuntimeError(
            "Simulated cancellation failure"
        )

        result = manager.cancel_power_action()

        pprint(result)

        assert result["success"] is True

        assert manager.get_pending_action() is None
        assert manager._pending_timer is None
        assert manager._pending_token is None

        manager._execute_power_action(
            "shutdown_workstation",
            token
        )

        execute.assert_not_called()

        print("Operation safely invalidated despite timer failure.")


if __name__ == "__main__":
    main()
