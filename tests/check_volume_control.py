from tools.audio_manager import AudioManager
import time


audio = AudioManager()

original_volume = audio.get_volume()

print(f"Original volume: {original_volume}%")

try:

    print("\n--- Test 1: Set volume to 30% ---")
    print(f"Success: {audio.set_volume(30)}")
    print(f"Current volume: {audio.get_volume()}%")

    time.sleep(2)

    print("\n--- Test 2: Set volume to 50% ---")
    print(f"Success: {audio.set_volume(50)}")
    print(f"Current volume: {audio.get_volume()}%")

    time.sleep(2)

    print("\n--- Test 3: Set volume to 20% ---")
    print(f"Success: {audio.set_volume(20)}")
    print(f"Current volume: {audio.get_volume()}%")

    print("\n--- Test 4: Invalid volume ---")
    print(f"Success: {audio.set_volume(150)}")

    print("\n--- Test 5: Negative volume ---")
    print(f"Success: {audio.set_volume(-10)}")

    print("\n--- Test 6: Invalid data type ---")
    print(f"Success: {audio.set_volume('50')}")

    print("\n--- Test 7: Boolean input ---")
    print(f"Success: {audio.set_volume(True)}")

finally:

    print("\n--- Restoring original volume ---")

    if original_volume is not None:
        print(f"Success: {audio.set_volume(original_volume)}")

    print(f"Current volume: {audio.get_volume()}%")