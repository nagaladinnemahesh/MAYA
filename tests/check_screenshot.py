from tools.screenshot_manager import ScreenshotManager
from pathlib import Path
from pprint import pprint


manager = ScreenshotManager()


print("--- Test 1: Full-screen screenshot ---")

result = manager.capture_full_screen()

pprint(result)


if result["success"]:

    filepath = Path(result["filepath"])

    print("\n--- Test 2: File existence ---")

    print(f"File exists: {filepath.is_file()}")

    print("\n--- Test 3: File size ---")

    size_kb = filepath.stat().st_size / 1024

    print(f"File size: {size_kb:.2f} KB")

    print("\n--- Test 4: Screenshot resolution ---")

    print(f"{result['width']} x {result['height']}")

    print("\n--- Test 5: PNG signature validation ---")

    with filepath.open("rb") as image_file:

        signature = image_file.read(8)

    print(
        f"Valid PNG signature: "
        f"{signature == bytes.fromhex('89504e470d0a1a0a')}"
    )

else:

    print("Screenshot capture failed.")