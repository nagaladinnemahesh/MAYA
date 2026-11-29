from tools.audio_manager import AudioManager


audio = AudioManager()

original_volume = audio.get_volume()
original_mute = audio.is_muted()

print(f"Original volume: {original_volume}%")
print(f"Original mute status: {original_mute}")

if original_volume is None or original_mute is None:
    raise SystemExit("Unable to retrieve original audio state.")

try:

    audio.set_volume(30)

    print("\n--- Test 1: Mute audio ---")
    print(f"Success: {audio.mute()}")
    print(f"Muted: {audio.is_muted()}")
    print(f"Volume: {audio.get_volume()}%")

    print("\n--- Test 2: Unmute audio ---")
    print(f"Success: {audio.unmute()}")
    print(f"Muted: {audio.is_muted()}")
    print(f"Volume: {audio.get_volume()}%")

    print("\n--- Test 3: Repeated mute ---")
    print(f"First mute: {audio.mute()}")
    print(f"Second mute: {audio.mute()}")
    print(f"Muted: {audio.is_muted()}")

    print("\n--- Test 4: Repeated unmute ---")
    print(f"First unmute: {audio.unmute()}")
    print(f"Second unmute: {audio.unmute()}")
    print(f"Muted: {audio.is_muted()}")

    print("\n--- Test 5: Volume preservation ---")
    print(f"Current volume: {audio.get_volume()}%")
    print(f"Volume preserved: {audio.get_volume() == 30}")

finally:

    print("\n--- Restoring original audio state ---")

    audio.mute()

    print(f"Volume restored: {audio.set_volume(original_volume)}")

    if original_mute:
        print(f"Mute restored: {audio.mute()}")
    else:
        print(f"Mute restored: {audio.unmute()}")

    print(f"Current volume: {audio.get_volume()}%")
    print(f"Muted: {audio.is_muted()}")