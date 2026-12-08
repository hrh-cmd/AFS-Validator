import flet as ft

from views.theme import ACCENT, SUCCESS, heading, input_border, outlined_button_style

INVITATION_TYPES = [
    "Service review",
    "Service & Product review using SKU",
    "Service & Product Review(add/update Product Review)",
]


class MenuPanel:
    """Left panel: AFS email, invitation type, recipient summary and actions."""

    def __init__(self, controller):
        on_change = lambda _: controller.on_input_changed()

        self.afs_email_entry = ft.TextField(
            label="AFS email:",
            hint_text="AFS email",
            border=input_border(),
            on_change=on_change,
        )
        self.invitation_type = ft.Dropdown(
            label="Select invitation type:",
            options=[ft.DropdownOption(t) for t in INVITATION_TYPES],
            border=input_border(),
            text_size=12,
            expand=True,
            on_select=on_change,
        )

        self.to_label = ft.Text("To: ", weight=ft.FontWeight.BOLD, size=13)
        self.bcc_label = ft.Text("bcc: ", size=11, color=ft.Colors.GREY_400)
        self.mode_hint = ft.Text("", size=11, color=ft.Colors.GREY_500, italic=True)

        buttons = [
            ft.Button(
                "Validate JSON",
                icon=ft.Icons.CODE,
                style=outlined_button_style(),
                on_click=lambda _: controller.open_validate_json(),
            ),
            ft.Button(
                "Settings",
                icon=ft.Icons.SETTINGS,
                style=outlined_button_style(ACCENT),
                on_click=lambda _: controller.open_settings(),
            ),
            ft.Button(
                "Send Email",
                icon=ft.Icons.SEND,
                style=ft.ButtonStyle(
                    color=ft.Colors.WHITE,
                    bgcolor=SUCCESS,
                    shape=ft.RoundedRectangleBorder(radius=6),
                ),
                on_click=lambda _: controller.send_email(),
            ),
        ]

        self.control = ft.Column(
            controls=[
                ft.Column(
                    controls=[
                        heading("Email Settings"),
                        self.afs_email_entry,
                        ft.Row([self.invitation_type]),
                        ft.Container(
                            content=ft.Column([self.to_label, self.bcc_label, self.mode_hint], spacing=5),
                            padding=ft.Padding.only(left=5, top=25),
                        ),
                    ],
                    spacing=10,
                ),
                ft.Column(buttons, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, spacing=10),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            expand=True,
        )

    def get_state(self) -> dict:
        return {
            "afs_email": self.afs_email_entry.value,
            "invitation_type": self.invitation_type.value,
        }

    def update_view(self, config: dict, settings: dict):
        afs_email = config.get("afs_email", "")
        self.afs_email_entry.value = afs_email
        self.invitation_type.value = _match_invitation_type(config.get("invitation_type"))
        self.mode_hint.value = f"Mode: {self.invitation_type.value}"

        if config.get("sendAfsDirect") == "on":
            self.to_label.value = f"To: {afs_email}"
            self.to_label.color = ft.Colors.PRIMARY
            self.bcc_label.visible = False
        else:
            recipient = settings.get("recipientEmail", {}).get("value", "...")
            self.to_label.value = f"To: {recipient}"
            self.to_label.color = None
            self.bcc_label.value = f"bcc: {afs_email}"
            self.bcc_label.visible = True


def _match_invitation_type(value: str | None) -> str:
    """Map a stored invitation type (any casing) to one of the dropdown options."""
    for option in INVITATION_TYPES:
        if value and option.lower() == value.lower():
            return option
    return INVITATION_TYPES[0]
