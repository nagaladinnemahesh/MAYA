from tools.audio_manager import AudioManager


audio = AudioManager()

original_volume = audio.get_volume()

print(f"Original volume: {original_volume}%")

try:

    print("\n--- Test 1: Increase by default amount ---")
    audio.set_volume(50)
    print(f"Success: {audio.increase_volume()}")
    print(f"Current volume: {audio.get_volume()}%")

    print("\n--- Test 2: Decrease by default amount ---")
    print(f"Success: {audio.decrease_volume()}")
    print(f"Current volume: {audio.get_volume()}%")

    print("\n--- Test 3: Custom increase ---")
    print(f"Success: {audio.increase_volume(25)}")
    print(f"Current volume: {audio.get_volume()}%")

    print("\n--- Test 4: Custom decrease ---")
    print(f"Success: {audio.decrease_volume(30)}")
    print(f"Current volume: {audio.get_volume()}%")

    print("\n--- Test 5: Upper boundary ---")
    audio.set_volume(95)
    print(f"Success: {audio.increase_volume(10)}")
    print(f"Current volume: {audio.get_volume()}%")

    print("\n--- Test 6: Lower boundary ---")
    audio.set_volume(5)
    print(f"Success: {audio.decrease_volume(10)}")
    print(f"Current volume: {audio.get_volume()}%")

    print("\n--- Test 7: Invalid negative amount ---")
    print(f"Success: {audio.increase_volume(-10)}")

    print("\n--- Test 8: Invalid string amount ---")
    print(f"Success: {audio.decrease_volume('10')}")

    print("\n--- Test 9: Invalid boolean amount ---")
    print(f"Success: {audio.increase_volume(True)}")

    print("\n--- Test 10: Invalid excessive amount ---")
    print(f"Success: {audio.increase_volume(150)}")

finally:

    print("\n--- Restoring original volume ---")

    if original_volume is not None:
        print(f"Success: {audio.set_volume(original_volume)}")

    print(f"Current volume: {audio.get_volume()}%")