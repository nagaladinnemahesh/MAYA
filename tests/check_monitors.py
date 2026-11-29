from mss import MSS


with MSS() as screen:

    monitors = screen.monitors

    print("--- Display Configuration ---")

    print(f"Physical monitors: {len(monitors) - 1}")

    for index, monitor in enumerate(monitors):

        print(f"\n--- Monitor {index} ---")

        if index == 0:
            print("Type: Combined virtual desktop")
        else:
            print("Type: Individual monitor")

        print(f"Width: {monitor['width']} pixels")
        print(f"Height: {monitor['height']} pixels")
        print(f"Left: {monitor['left']}")
        print(f"Top: {monitor['top']}")

        print(
            f"Resolution: "
            f"{monitor['width']} x {monitor['height']}"
        )