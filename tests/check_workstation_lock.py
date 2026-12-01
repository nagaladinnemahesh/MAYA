
from pprint import pprint
from unittest.mock import patch

from tools.workstation_manager import WorkstationManager


def main():

    workstation = WorkstationManager()

    print("\nTEST 1: Lock without confirmation")
    result = workstation.lock_workstation()
    pprint(result)
    assert result["success"] is False

    print("\nTEST 2: Lock with confirmation")
    result = workstation.lock_workstation(confirmed=True)
    pprint(result)
    assert result["success"] is True
    assert result["simulated"] is True

    print("\nTEST 3: Invalid string confirmation")
    result = workstation.lock_workstation(confirmed="yes")
    pprint(result)
    assert result["success"] is False

    print("\nTEST 4: Invalid integer confirmation")
    result = workstation.lock_workstation(confirmed=1)
    pprint(result)
    assert result["success"] is False

    print("\nTEST 5: Unsupported operating system")

    with patch("platform.system", return_value="Linux"):
        unsupported = WorkstationManager()
        result = unsupported.lock_workstation(confirmed=True)
        pprint(result)
        assert result["success"] is False

    print("\nTEST 6: Simulation prevents native API execution")

    with patch("ctypes.WinDLL") as native_api:
        result = workstation.lock_workstation(confirmed=True)
        native_api.assert_not_called()
        assert result["success"] is True
        print("Native Windows API was not called.")

    print("\nAll workstation lock tests passed.")


if __name__ == "__main__":
    main()
