from pycaw.pycaw import AudioUtilities


def main():

    print("\n--- Default Audio Device ---")

    try:
        device = AudioUtilities.GetSpeakers()

        print(f"Device type: {type(device).__name__}")
        print(f"Device: {device}")

        print("\n--- Available Audio Devices ---")

        devices = AudioUtilities.GetAllDevices()

        for index, audio_device in enumerate(devices, start=1):
            print(f"{index}. {audio_device}")

    except Exception as error:
        print(f"Audio initialization error: {error}")


if __name__ == "__main__":
    main()