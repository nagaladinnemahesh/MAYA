from tools.audio_manager import AudioManager


audio = AudioManager()

print("\n--- Test 1: Default audio device ---")
print(audio.get_device_name())

print("\n--- Test 2: Current system volume ---")
print(f"Volume: {audio.get_volume()}%")

print("\n--- Test 3: Mute status ---")
print(f"Muted: {audio.is_muted()}")