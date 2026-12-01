
from pprint import pprint
from tools.workstation_manager import WorkstationManager


def main():
    workstation = WorkstationManager()

    print("\nTEST 1: Operating system support")
    print(workstation.is_supported())

    print("\nTEST 2: Simulation mode")
    print(workstation.is_simulation_mode())

    print("\nTEST 3: Workstation information")
    pprint(workstation.get_workstation_information())

    print("\nTEST 4: Structured success response")
    pprint(workstation.create_result(
        True,
        "test",
        "Test completed successfully."
    ))

    print("\nTEST 5: Structured failure response")
    pprint(workstation.create_result(
        False,
        "test",
        "Test operation failed."
    ))

    print("\nTEST 6: Invalid simulation mode")

    try:
        WorkstationManager(simulation_mode="yes")
    except TypeError as error:
        print(error)


if __name__ == "__main__":
    main()
