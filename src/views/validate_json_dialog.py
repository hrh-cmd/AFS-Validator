import flet as ft

from views.theme import MONOSPACE, SURFACE, input_border, outlined_button_style, panel


class ValidateJsonDialog:
    """Two-column dialog: editable JSON on the left, validation result on the right."""

    def __init__(self, controller, json_str: str = ""):
        self._controller = controller

        self.json_field = ft.TextField(
            value=json_str,
            multiline=True,
            expand=True,
            text_style=MONOSPACE,
            bgcolor=SURFACE,
            border=ft.NoInputBorder(),
        )
        self.result_field = ft.TextField(
            multiline=True,
            read_only=True,
            expand=True,
            text_style=MONOSPACE,
            bgcolor=SURFACE,
            border=input_border(),
        )

        def column(title: str, *controls: ft.Control) -> ft.Column:
            return ft.Column(
                [ft.Text(title, weight=ft.FontWeight.BOLD), *controls],
                expand=True,
                spacing=10,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            )

        self.dialog = ft.AlertDialog(
            title=ft.Text("Validate JSON", color=ft.Colors.PRIMARY, weight=ft.FontWeight.BOLD),
            bgcolor=SURFACE,
            content=ft.Container(
                content=ft.Row(
                    controls=[
                        column(
                            "JSON Data",
                            panel(self.json_field, radius=10, padding=10),
                            ft.Button(
                                "Validate JSON",
                                icon=ft.Icons.CHECK_CIRCLE,
                                style=outlined_button_style(),
                                on_click=lambda _: self.perform_validation(),
                            ),
                        ),
                        column("Validation Result", panel(self.result_field, radius=10, padding=10)),
                    ],
                    spacing=20,
                    expand=True,
                    vertical_alignment=ft.CrossAxisAlignment.STRETCH,
                ),
                width=1000,
                height=600,
            ),
            actions=[
                ft.TextButton(
                    "Close",
                    style=ft.ButtonStyle(color=ft.Colors.PRIMARY),
                    on_click=lambda _: controller.close_dialog(),
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )

    def perform_validation(self):
        is_valid, message = self._controller.validate_json(self.json_field.value)
        self.result_field.value = message
        color = ft.Colors.GREEN_400 if is_valid else ft.Colors.RED_400
        self.result_field.border = input_border(color, color)
        self.dialog.update()
