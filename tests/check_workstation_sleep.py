
from pprint import pprint
from unittest.mock import patch

from tools.workstation_manager import WorkstationManager


def main():

    workstation = WorkstationManager()

    print("\nTEST 1: Sleep without confirmation")
    result = workstation.sleep_workstation()
    pprint(result)
    assert result["success"] is False

    print("\nTEST 2: Sleep with confirmation")
    result = workstation.sleep_workstation(confirmed=True)
    pprint(result)
    assert result["success"] is True
    assert result["simulated"] is True

    print("\nTEST 3: Invalid string confirmation")
    result = workstation.sleep_workstation(confirmed="yes")
    pprint(result)
    assert result["success"] is False

    print("\nTEST 4: Invalid integer confirmation")
    result = workstation.sleep_workstation(confirmed=1)
    pprint(result)
    assert result["success"] is False

    print("\nTEST 5: Unsupported operating system")

    with patch("platform.system", return_value="Linux"):
        unsupported = WorkstationManager()
        result = unsupported.sleep_workstation(confirmed=True)
        pprint(result)
        assert result["success"] is False

    print("\nTEST 6: Simulation prevents native API execution")

    with patch("ctypes.WinDLL") as native_api:
        result = workstation.sleep_workstation(confirmed=True)
        native_api.assert_not_called()
        assert result["success"] is True
        print("Native Windows API was not called.")

    print("\nTEST 7: Mocked live execution")

    with patch("ctypes.WinDLL") as native_api:

        suspend = native_api.return_value.SetSuspendState
        suspend.return_value = 1

        live_workstation = WorkstationManager(
            simulation_mode=False
        )

        result = live_workstation.sleep_workstation(
            confirmed=True
        )

        pprint(result)

        suspend.assert_called_once_with(0, 0, 0)

        assert result["success"] is True
        assert result["simulated"] is False

    print("\nTEST 8: Native API failure")

    with patch("ctypes.WinDLL") as native_api:

        native_api.side_effect = OSError(
            "Simulated Windows API failure"
        )

        live_workstation = WorkstationManager(
            simulation_mode=False
        )

        result = live_workstation.sleep_workstation(
            confirmed=True
        )

        pprint(result)
        assert result["success"] is False

    print("\nAll workstation sleep tests passed.")


if __name__ == "__main__":
    main()
