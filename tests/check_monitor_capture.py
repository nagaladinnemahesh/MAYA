from tools.screenshot_manager import ScreenshotManager
from pprint import pprint
from pathlib import Path


manager = ScreenshotManager()


print("--- Test 1: Capture monitor 1 ---")

result = manager.capture_monitor(1)

pprint(result)

if result["success"]:

    filepath = Path(result["filepath"])

    print(f"File exists: {filepath.is_file()}")


print("\n--- Test 2: Invalid monitor ---")

pprint(manager.capture_monitor(99))


print("\n--- Test 3: Virtual monitor rejection ---")

pprint(manager.capture_monitor(0))


print("\n--- Test 4: Negative monitor index ---")

pprint(manager.capture_monitor(-1))


print("\n--- Test 5: Invalid data type ---")

pprint(manager.capture_monitor("1"))


print("\n--- Test 6: Boolean input ---")

pprint(manager.capture_monitor(True))


print("\n--- Test 7: Default monitor capture ---")

pprint(manager.capture_monitor())