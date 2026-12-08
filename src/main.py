import datetime
import traceback
from pathlib import Path

import flet as ft

from controllers.main_controller import MainController
from views.theme import ACCENT, PAGE_BG

ERROR_LOG = Path.home() / "AFS-Validator-error.log"


def main(page: ft.Page):
    page.title = "AFS - Validator"
    page.theme_mode = ft.ThemeMode.DARK
    page.theme = ft.Theme(color_scheme_seed=ACCENT)
    page.dark_theme = ft.Theme(color_scheme_seed=ACCENT)
    page.bgcolor = PAGE_BG
    page.padding = 20
    page.window.width = 1300
    page.window.height = 900

    try:
        MainController(page).run()
    except Exception:
        # Packaged windowed apps have no console, so keep a crash log.
        with ERROR_LOG.open("a") as f:
            f.write(f"\n--- Crash at {datetime.datetime.now()} ---\n")
            traceback.print_exc(file=f)
        raise


if __name__ == "__main__":
    ft.run(main)
