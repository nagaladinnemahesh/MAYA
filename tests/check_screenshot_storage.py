from tools.screenshot_manager import ScreenshotManager
from pprint import pprint
from pathlib import Path


manager = ScreenshotManager()


print("--- Test 1: Screenshot directory ---")

print(manager.get_screenshot_directory())


print("\n--- Test 2: Directory existence ---")

directory = Path(manager.get_screenshot_directory())

print(directory.is_dir())


print("\n--- Test 3: Available screenshots ---")

pprint(manager.list_screenshots())


print("\n--- Test 4: Latest screenshot ---")

pprint(manager.get_latest_screenshot())


print("\n--- Test 5: Screenshot count ---")

print(manager.get_screenshot_count())


print("\n--- Test 6: Storage usage ---")

pprint(manager.get_storage_usage())