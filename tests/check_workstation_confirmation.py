
from unittest.mock import patch

from core.command_processor import CommandProcessor


def main():

    processor = CommandProcessor()

    assert processor.workstation.is_simulation_mode()

    with patch("ctypes.WinDLL") as native_api, \
         patch("threading.Timer") as timer, \
         patch("subprocess.run") as execute:

        print("\nTEST 1: Workstation status")

        response = processor.process("workstation status")
        print(response)
        assert "simulation" in response.lower()

        print("\nTEST 2: Lock confirmation")

        response = processor.process("lock my computer")
        print(response)
        assert processor.confirmation_manager.has_pending_action()

        response = processor.process("confirm")
        print(response)
        assert "simulation" in response.lower()

        print("\nTEST 3: Sleep confirmation")

        print(processor.process("put my computer to sleep"))

        response = processor.process("confirm")
        print(response)
        assert "simulation" in response.lower()

        print("\nTEST 4: Shutdown confirmation")

        print(processor.process("shut down my computer"))

        response = processor.process("confirm")
        print(response)
        assert "simulation" in response.lower()

        print("\nTEST 5: Restart confirmation")

        print(processor.process("restart my computer"))

        response = processor.process("confirm")
        print(response)
        assert "simulation" in response.lower()

        print("\nTEST 6: Cancel confirmation")

        print(processor.process("shut down my computer"))

        response = processor.process("cancel")
        print(response)

        assert not processor.confirmation_manager.has_pending_action()

        print("\nTEST 7: Duplicate confirmation")

        response = processor.process("confirm")
        print(response)
        assert "no active action" in response.lower()

        print("\nTEST 8: Unrelated command")

        print(processor.process("restart my computer"))

        response = processor.process("what is the time")
        print(response)

        assert not processor.confirmation_manager.has_pending_action()

        print("\nTEST 9: Cancel scheduled power operation")

        response = processor.process("cancel shutdown")
        print(response)
        assert "no workstation power operation" in response.lower()

        print("\nTEST 10: Simulation safety")

        native_api.assert_not_called()
        timer.assert_not_called()
        execute.assert_not_called()

        print("No native workstation operations were executed.")

    print("\nAll workstation integration tests passed.")


if __name__ == "__main__":
    main()
