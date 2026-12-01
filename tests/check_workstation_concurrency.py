
import threading

from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

from tools.workstation_manager import WorkstationManager


def main():

    with patch("threading.Timer") as timer, \
         patch("subprocess.run") as execute:

        manager = WorkstationManager(
            simulation_mode=False
        )

        print("\nTEST 1: Concurrent scheduling")

        barrier = threading.Barrier(2)

        def schedule_shutdown():
            barrier.wait(timeout=5)

            return manager.schedule_shutdown(
                confirmed=True
            )

        def schedule_restart():
            barrier.wait(timeout=5)

            return manager.schedule_restart(
                confirmed=True
            )

        with ThreadPoolExecutor(max_workers=2) as pool:

            first = pool.submit(schedule_shutdown)
            second = pool.submit(schedule_restart)

            results = [
                first.result(timeout=10),
                second.result(timeout=10)
            ]

        successful = sum(
            result["success"] for result in results
        )

        assert successful == 1
        assert manager.get_pending_action() is not None

        timer.assert_called_once()

        print("Only one power operation was scheduled.")

        assert manager.cancel_power_action()["success"]

        print("\nTEST 2: Concurrent cancellation")

        assert manager.schedule_shutdown(
            confirmed=True
        )["success"]

        barrier = threading.Barrier(2)

        def cancel_operation():
            barrier.wait(timeout=5)
            return manager.cancel_power_action()

        with ThreadPoolExecutor(max_workers=2) as pool:

            first = pool.submit(cancel_operation)
            second = pool.submit(cancel_operation)

            results = [
                first.result(timeout=10),
                second.result(timeout=10)
            ]

        successful = sum(
            result["success"] for result in results
        )

        assert successful == 1
        assert manager.get_pending_action() is None

        print("Only one cancellation was accepted.")

        print("\nTEST 3: Concurrent callback execution")

        execute.reset_mock()

        assert manager.schedule_restart(
            confirmed=True
        )["success"]

        token = manager._pending_token

        barrier = threading.Barrier(2)

        def execute_callback():
            barrier.wait(timeout=5)

            manager._execute_power_action(
                "restart_workstation",
                token
            )

        with ThreadPoolExecutor(max_workers=2) as pool:

            first = pool.submit(execute_callback)
            second = pool.submit(execute_callback)

            first.result(timeout=10)
            second.result(timeout=10)

        execute.assert_called_once()

        assert manager.get_pending_action() is None

        print("Duplicate concurrent execution prevented.")

        print("\nTEST 4: Cancellation versus execution")

        cancellation_wins = 0
        execution_wins = 0

        for iteration in range(50):

            execute.reset_mock()

            assert manager.schedule_shutdown(
                confirmed=True
            )["success"]

            token = manager._pending_token

            barrier = threading.Barrier(2)

            def cancel():
                barrier.wait(timeout=5)
                return manager.cancel_power_action()

            def dispatch():
                barrier.wait(timeout=5)

                manager._execute_power_action(
                    "shutdown_workstation",
                    token
                )

            with ThreadPoolExecutor(max_workers=2) as pool:

                cancellation = pool.submit(cancel)
                execution = pool.submit(dispatch)

                result = cancellation.result(timeout=10)
                execution.result(timeout=10)

            if result["success"]:

                execute.assert_not_called()
                cancellation_wins += 1

            else:

                execute.assert_called_once()
                execution_wins += 1

            assert manager.get_pending_action() is None
            assert manager._pending_token is None
            assert manager._pending_timer is None

        print(f"Cancellation wins: {cancellation_wins}")
        print(f"Execution wins: {execution_wins}")
        print("All 50 race iterations remained consistent.")

        print("\nTEST 5: Recovery after concurrent operations")

        execute.reset_mock()

        assert manager.schedule_restart(
            confirmed=True
        )["success"]

        assert manager.cancel_power_action()["success"]

        assert manager.get_pending_action() is None

        execute.assert_not_called()

        print("Workstation manager remains operational.")

    print("\nAll workstation concurrency tests passed.")


if __name__ == "__main__":
    main()
