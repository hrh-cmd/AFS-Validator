import flet as ft

from views.menu_panel import MenuPanel
from views.parameters_panel import ParametersPanel
from views.preview_panel import PreviewPanel
from views.theme import panel


class MainView:
    """Three-column layout: email settings | payload preview | parameters."""

    def __init__(self, controller, data: dict):
        self.menu_view = MenuPanel(controller)
        self.email_view = PreviewPanel()
        self.settings_view = ParametersPanel(
            controller,
            data.get("settings", {}),
            data.get("templates", {}),
            data.get("locale", {}),
            data.get("productTemplates", {}),
        )

        self.control = ft.Row(
            controls=[
                panel(self.menu_view.control, expand=2),
                panel(self.email_view.control, expand=3),
                panel(self.settings_view.control, expand=2),
            ],
            expand=True,
            vertical_alignment=ft.CrossAxisAlignment.STRETCH,
            spacing=15,
        )

    def update_components(self, data: dict):
        """Push the latest model state into all passive UI components."""
        config = data.get("config", {})
        settings = data.get("settings", {})

        self.menu_view.update_view(config, settings)
        self.settings_view.update_view(settings)
        self.email_view.set_content(data.get("payload", {}).get("html", ""))
