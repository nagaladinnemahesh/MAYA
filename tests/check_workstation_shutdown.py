
from pprint import pprint
from unittest.mock import patch

from tools.workstation_manager import WorkstationManager


def main():

    workstation = WorkstationManager()

    print("\nTEST 1: Shutdown without confirmation")
    result = workstation.schedule_shutdown()
    pprint(result)
    assert result["success"] is False

    print("\nTEST 2: Simulated shutdown")
    result = workstation.schedule_shutdown(confirmed=True)
    pprint(result)
    assert result["success"] is True
    assert result["simulated"] is True

    print("\nTEST 3: Invalid confirmation")
    result = workstation.schedule_shutdown(confirmed="yes")
    pprint(result)
    assert result["success"] is False

    print("\nTEST 4: Invalid delays")

    for delay in [-1, 0, 10, 301, "60", True]:

        result = workstation.schedule_shutdown(
            confirmed=True,
            delay=delay
        )

        assert result["success"] is False
        print(f"Rejected delay: {delay!r}")

    print("\nTEST 5: Unsupported operating system")

    with patch("platform.system", return_value="Linux"):

        unsupported = WorkstationManager()

        result = unsupported.schedule_shutdown(
            confirmed=True
        )

        pprint(result)
        assert result["success"] is False

    print("\nTEST 6: Simulation prevents timer creation")

    with patch("threading.Timer") as timer:

        result = workstation.schedule_shutdown(
            confirmed=True
        )

        timer.assert_not_called()
        assert result["success"] is True
        assert workstation.get_pending_action() is None

        print("No background timer was created.")

    print("\nTEST 7: Mocked live scheduling and execution")

    with patch("threading.Timer") as timer:
        with patch("subprocess.run") as execute:

            live = WorkstationManager(
                simulation_mode=False
            )

            result = live.schedule_shutdown(
                confirmed=True,
                delay=60
            )

            pprint(result)

            assert result["success"] is True

            assert live.get_pending_action() == \
                "shutdown_workstation"

            token = live._pending_token

            timer.assert_called_once_with(
                60,
                live._execute_power_action,
                args=("shutdown_workstation", token)
            )

            timer.return_value.start.assert_called_once()

            execute.assert_not_called()

            print("\nTEST 8: Duplicate scheduling")

            result = live.schedule_shutdown(
                confirmed=True
            )

            pprint(result)
            assert result["success"] is False

            print("\nTEST 9: Execute scheduled callback")

            live._execute_power_action(
                "shutdown_workstation",
                token
            )

            execute.assert_called_once_with(
                ["shutdown.exe", "/s", "/t", "0"],
                check=True,
                capture_output=True,
                text=True,
                timeout=10
            )

            assert live.get_pending_action() is None

            print("Mocked shutdown executed successfully.")

    print("\nAll workstation shutdown tests passed.")


if __name__ == "__main__":
    main()
