from mss import MSS
from mss.tools import to_png
from pathlib import Path
from datetime import datetime


class ScreenshotManager:

    def __init__(self):

        self.project_root = Path(__file__).resolve().parent.parent

        self.screenshot_directory = (
            self.project_root / "data" / "screenshots"
        )
    
    def get_monitors(self):

        try:

            with MSS() as screen:

                monitors = []

                for index, monitor in enumerate(
                    screen.monitors
                ):

                    monitors.append({
                        "index": index,
                        "type": (
                            "virtual"
                            if index == 0
                            else "physical"
                        ),
                        "width": monitor["width"],
                        "height": monitor["height"],
                        "left": monitor["left"],
                        "top": monitor["top"]
                    })

                return monitors

        except Exception as error:

            print(f"Monitor detection error: {error}")

            return None

    def get_monitor_count(self):

        monitors = self.get_monitors()

        if monitors is None:
            return None

        return max(0, len(monitors) - 1)

    def get_monitor_information(self, monitor_index=1):

        if type(monitor_index) is not int:
            return None

        if monitor_index < 0:
            return None

        monitors = self.get_monitors()

        if monitors is None:
            return None

        if monitor_index >= len(monitors):
            return None

        return monitors[monitor_index]
    
    def capture_screen(self, monitor_index):

        if type(monitor_index) is not int:

            return {
                "success": False,
                "error": "Monitor index must be an integer."
            }

        if monitor_index < 0:

            return {
                "success": False,
                "error": "Monitor index cannot be negative."
            }

        try:

            with MSS() as screen:

                monitors = screen.monitors

                if monitor_index >= len(monitors):

                    return {
                        "success": False,
                        "error": "Monitor does not exist."
                    }

                monitor = monitors[monitor_index]

                screenshot = screen.grab(monitor)

                self.screenshot_directory.mkdir(
                    parents=True,
                    exist_ok=True
                )

                timestamp = datetime.now().strftime(
                    "%Y%m%d_%H%M%S_%f"
                )

                capture_type = (
                    "full"
                    if monitor_index == 0
                    else f"monitor_{monitor_index}"
                )

                filename = (
                    f"screenshot_{capture_type}_{timestamp}.png"
                )

                filepath = self.screenshot_directory / filename

                to_png(
                    screenshot.rgb,
                    screenshot.size,
                    output=str(filepath)
                )

            return {
                "success": True,
                "filepath": str(filepath),
                "filename": filename,
                "width": screenshot.width,
                "height": screenshot.height,
                "monitor_index": monitor_index
            }

        except Exception as error:

            print(f"Screenshot capture error: {error}")

            return {
                "success": False,
                "error": str(error)
            }

    def capture_full_screen(self):

        return self.capture_screen(0)

    def capture_monitor(self, monitor_index=1):

        if type(monitor_index) is not int:

            return {
                "success": False,
                "error": "Monitor index must be an integer."
            }

        if monitor_index < 1:

            return {
                "success": False,
                "error": "Physical monitor index must be at least 1."
            }

        return self.capture_screen(monitor_index)
    
    def get_screenshot_directory(self):

        return str(self.screenshot_directory)
    
    def list_screenshots(self):

        try:

            if not self.screenshot_directory.exists():
                return []

            screenshots = []

            for filepath in self.screenshot_directory.glob(
                "screenshot_*.png"
            ):

                if not filepath.is_file() or filepath.is_symlink():
                    continue

                file_info = filepath.stat()

                screenshots.append({
                    "filename": filepath.name,
                    "filepath": str(filepath),
                    "size_bytes": file_info.st_size,
                    "modified_at": file_info.st_mtime
                })

            screenshots.sort(
                key=lambda screenshot: screenshot["modified_at"],
                reverse=True
            )

            return screenshots

        except Exception as error:

            print(f"Screenshot listing error: {error}")

            return None
        
    def get_latest_screenshot(self):

        screenshots = self.list_screenshots()

        if not screenshots:
            return None

        return screenshots[0]
    

    def get_screenshot_count(self):

        screenshots = self.list_screenshots()

        if screenshots is None:
            return None

        return len(screenshots)
    
    def get_storage_usage(self):

        screenshots = self.list_screenshots()

        if screenshots is None:
            return None

        total_bytes = sum(
            screenshot["size_bytes"]
            for screenshot in screenshots
        )

        return {
            "screenshot_count": len(screenshots),
            "total_bytes": total_bytes,
            "total_kb": round(total_bytes / 1024, 2),
            "total_mb": round(total_bytes / (1024 ** 2), 2)
        }