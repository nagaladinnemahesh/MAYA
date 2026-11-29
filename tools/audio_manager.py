from pycaw.pycaw import AudioUtilities


class AudioManager:

    def get_audio_device(self):

        return AudioUtilities.GetSpeakers()

    def get_volume_interface(self):

        device = self.get_audio_device()

        return device.EndpointVolume

    def get_device_name(self):

        try:
            device = self.get_audio_device()

            return device.FriendlyName

        except Exception as error:
            print(f"Audio device error: {error}")
            return None

    def get_volume(self):

        try:
            volume = self.get_volume_interface()

            scalar = volume.GetMasterVolumeLevelScalar()

            percentage = round(scalar * 100)

            return percentage

        except Exception as error:
            print(f"Volume retrieval error: {error}")
            return None
        
    def set_volume(self, percentage):

        if isinstance(percentage, bool):
            return False

        if not isinstance(percentage, (int, float)):
            return False

        if not 0 <= percentage <= 100:
            return False

        try:
            volume = self.get_volume_interface()

            scalar = percentage / 100

            volume.SetMasterVolumeLevelScalar(
                scalar,
                None
            )

            return True

        except Exception as error:
            print(f"Volume modification error: {error}")
            return False
        
    def increase_volume(self, amount=10):

        if isinstance(amount, bool):
            return False

        if not isinstance(amount, int):
            return False

        if not 1 <= amount <= 100:
            return False

        current_volume = self.get_volume()

        if current_volume is None:
            return False

        target_volume = min(100, current_volume + amount)

        return self.set_volume(target_volume)
    
    def decrease_volume(self, amount=10):

        if isinstance(amount, bool):
            return False

        if not isinstance(amount, int):
            return False

        if not 1 <= amount <= 100:
            return False

        current_volume = self.get_volume()

        if current_volume is None:
            return False

        target_volume = max(0, current_volume - amount)

        return self.set_volume(target_volume)
    
    def mute(self):

        try:
            volume = self.get_volume_interface()

            volume.SetMute(1, None)

            return True

        except Exception as error:
            print(f"Audio mute error: {error}")
            return False
    
    def unmute(self):

        try:
            volume = self.get_volume_interface()

            volume.SetMute(0, None)

            return True

        except Exception as error:
            print(f"Audio unmute error: {error}")
            return False

    def is_muted(self):

        try:
            volume = self.get_volume_interface()

            return bool(volume.GetMute())

        except Exception as error:
            print(f"Mute status error: {error}")
            return None