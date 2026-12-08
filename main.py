import sys
import os
import datetime
import traceback

# Resolve the root directory for both development and frozen (PyInstaller) execution
bundle_dir = getattr(sys, '_MEIPASS', None) if getattr(sys, 'frozen', False) else None
sys.path.append(bundle_dir or os.path.dirname(os.path.abspath(__file__)))

import flet as ft
from controllers.main_controller import MainController
from views.theme import ACCENT, PAGE_BG

if __name__ == "__main__":
    def main(page: ft.Page):
        page.title = "AFS - Validator"
        page.theme_mode = ft.ThemeMode.DARK
        page.window_width = 1300
        page.window_height = 900
        page.bgcolor = PAGE_BG
        page.padding = 20
        
        # Use a modern font if possible (Flet handles system fonts well)
        page.theme = ft.Theme(
            color_scheme_seed=ACCENT,
        )
        
        try:
            app_controller = MainController(page)
            page.on_close = app_controller.on_closing
            app_controller.run()
        except Exception as e:
            # If frozen and windowed, errors might be invisible. 
            # Attempt to write to a log file in the user's home directory.
            log_path = os.path.expanduser("~/AFS-Validator-error.log")
            with open(log_path, "a") as f:
                f.write(f"\n--- Crash at {datetime.datetime.now()} ---\n")
                traceback.print_exc(file=f)
            raise

    ft.app(target=main)
