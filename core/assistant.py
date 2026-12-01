from config.settings import ASSISTANT_NAME, VERSION
from voice.text_to_speech import TextToSpeech
from voice.speech_to_text import SpeechToText
from core.command_processor import CommandProcessor


class Maya:

    def __init__(self):
        self.name = ASSISTANT_NAME
        self.version = VERSION

        self.voice = TextToSpeech()
        self.ears = SpeechToText()
        self.command_processor = CommandProcessor()

        self.running = True

    def speak(self, message):
        print(f"{self.name}: {message}")
        self.voice.speak(message)


    def start(self):

        print(f"Initializing {self.name}...")
        print(f"Version: {self.version}")

        try:

            self.ears.calibrate()

            self.speak("Hello sir. All systems are ready.")

            while self.running:

                command = self.ears.listen()

                if command is None:
                    continue

                print(f"You: {command}")

                command = command.strip()

                if command.lower() in [
                    "exit",
                    "goodbye",
                    "stop",
                    "shutdown maya"
                ]:

                    self.running = False
                    break

                response = self.command_processor.process(
                    command
                )

                self.speak(response)

        except KeyboardInterrupt:

            self.running = False

        finally:

            self.running = False

            try:

                cleaned = self.command_processor.cleanup()

                if cleaned:
                    self.speak("Goodbye sir.")

                else:
                    self.speak(
                        "Warning sir. I could not confirm "
                        "cancellation of the scheduled operation."
                    )

            except Exception as error:

                print(f"Assistant cleanup error: {error}")
