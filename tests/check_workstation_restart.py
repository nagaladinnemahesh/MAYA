
from pprint import pprint
from unittest.mock import patch

from tools.workstation_manager import WorkstationManager


def main():

    workstation = WorkstationManager()

    print("\nTEST 1: Restart without confirmation")

    result = workstation.schedule_restart()
    pprint(result)
    assert result["success"] is False

    print("\nTEST 2: Simulated restart")

    result = workstation.schedule_restart(confirmed=True)
    pprint(result)
    assert result["success"] is True
    assert result["simulated"] is True

    print("\nTEST 3: Invalid confirmations")

    for confirmation in ["yes", 1, None]:

        result = workstation.schedule_restart(
            confirmed=confirmation
        )

        assert result["success"] is False
        print(f"Rejected confirmation: {confirmation!r}")

    print("\nTEST 4: Invalid delays")

    for delay in [-1, 0, 10, 301, "60", True]:

        result = workstation.schedule_restart(
            confirmed=True,
            delay=delay
        )

        assert result["success"] is False
        print(f"Rejected delay: {delay!r}")

    print("\nTEST 5: Unsupported operating system")

    with patch("platform.system", return_value="Linux"):

        unsupported = WorkstationManager()

        result = unsupported.schedule_restart(
            confirmed=True
        )

        pprint(result)
        assert result["success"] is False

    print("\nTEST 6: Simulation safety")

    with patch("threading.Timer") as timer:
        with patch("subprocess.run") as execute:

            result = workstation.schedule_restart(
                confirmed=True
            )

            timer.assert_not_called()
            execute.assert_not_called()

            assert result["success"] is True
            assert workstation.get_pending_action() is None

            print("No timer or Windows command executed.")

    print("\nTEST 7: Mocked restart scheduling")

    with patch("threading.Timer") as timer:
        with patch("subprocess.run") as execute:

            live = WorkstationManager(
                simulation_mode=False
            )

            result = live.schedule_restart(
                confirmed=True
            )

            pprint(result)

            assert result["success"] is True
            assert live.get_pending_action() == \
                "restart_workstation"

            token = live._pending_token

            timer.assert_called_once_with(
                60,
                live._execute_power_action,
                args=("restart_workstation", token)
            )

            timer.return_value.start.assert_called_once()
            execute.assert_not_called()

            print("\nTEST 8: Conflicting shutdown request")

            result = live.schedule_shutdown(
                confirmed=True
            )

            pprint(result)
            assert result["success"] is False

            print("\nTEST 9: Invalid callback token")

            live._execute_power_action(
                "restart_workstation",
                object()
            )

            execute.assert_not_called()

            assert live.get_pending_action() == \
                "restart_workstation"

            print("Invalid callback rejected.")

            print("\nTEST 10: Mocked restart execution")

            live._execute_power_action(
                "restart_workstation",
                token
            )

            execute.assert_called_once_with(
                ["shutdown.exe", "/r", "/t", "0"],
                check=True,
                capture_output=True,
                text=True,
                timeout=10
            )

            assert live.get_pending_action() is None
            assert live._pending_token is None

            print("Mocked restart executed successfully.")

    print("\nAll workstation restart tests passed.")


if __name__ == "__main__":
    main()
