import flet as ft

from views.theme import MONOSPACE, SURFACE, heading, panel


class PreviewPanel:
    """Centre panel: the generated HTML email with the embedded JSON payload."""

    def __init__(self):
        self.email_body = ft.TextField(
            label="Email Preview / Payload",
            multiline=True,
            expand=True,
            text_style=MONOSPACE,
            border=ft.NoInputBorder(),
            bgcolor=SURFACE,
        )
        self.control = ft.Column(
            controls=[heading("Payload Preview"), panel(self.email_body, padding=0)],
            expand=True,
            spacing=10,
        )

    def set_content(self, html_content: str):
        self.email_body.value = html_content

    def get_content(self) -> str:
        return self.email_body.value or ""
