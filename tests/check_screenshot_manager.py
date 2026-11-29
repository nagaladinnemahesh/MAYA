from tools.screenshot_manager import ScreenshotManager
from pprint import pprint


manager = ScreenshotManager()


print("--- Test 1: Available monitors ---")

pprint(manager.get_monitors())


print("\n--- Test 2: Physical monitor count ---")

print(manager.get_monitor_count())


print("\n--- Test 3: Individual monitor information ---")

pprint(manager.get_monitor_information(1))


print("\n--- Test 4: Virtual desktop information ---")

pprint(manager.get_monitor_information(0))


print("\n--- Test 5: Invalid monitor index ---")

print(manager.get_monitor_information(99))


print("\n--- Test 6: Negative monitor index ---")

print(manager.get_monitor_information(-1))


print("\n--- Test 7: Invalid data type ---")

print(manager.get_monitor_information("1"))


print("\n--- Test 8: Boolean input ---")

print(manager.get_monitor_information(True))