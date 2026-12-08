import flet as ft

from views.theme import ACCENT, BORDER, SURFACE, heading, input_border


def _on_off(value: bool) -> str:
    return "on" if value else "off"


class SettingsDialog:
    """Modal dialog for AgentMail credentials and generation options."""

    def __init__(self, controller, config: dict):
        self.api_key_field = ft.TextField(
            label="AgentMail API Key",
            value=config.get("agentmail_api_key", ""),
            password=True,
            can_reveal_password=True,
            border=input_border(),
        )
        self.inbox_id_field = ft.TextField(
            label="AgentMail Inbox ID",
            value=config.get("agentmail_inbox_id", ""),
            border=input_border(),
        )
        self.send_afs_direct_switch = ft.Switch(
            label="Send AFS Direct",
            value=config.get("sendAfsDirect") == "on",
            active_color=ACCENT,
        )
        self.random_ref_switch = ft.Switch(
            label="Random Reference Number",
            value=config.get("randomReferenceNumber") == "on",
            active_color=ACCENT,
        )
        self.random_products_switch = ft.Switch(
            label="Generate Random Products",
            value=config.get("randomProducts") == "on",
            active_color=ACCENT,
            on_change=self._on_random_products_toggled,
        )
        self.random_products_count = ft.TextField(
            label="Number of Products",
            value=str(config.get("randomProductsCount", "3")),
            keyboard_type=ft.KeyboardType.NUMBER,
            border=input_border(),
            width=200,
            visible=self.random_products_switch.value,
        )

        self.dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Settings", color=ft.Colors.PRIMARY),
            bgcolor=SURFACE,
            content=ft.Container(
                content=ft.Column(
                    controls=[
                        heading("AgentMail Configuration", 16),
                        self.api_key_field,
                        self.inbox_id_field,
                        ft.Divider(color=BORDER),
                        heading("General Options", 16),
                        self.send_afs_direct_switch,
                        self.random_ref_switch,
                        ft.Divider(color=BORDER),
                        heading("Product Generation", 16),
                        self.random_products_switch,
                        self.random_products_count,
                    ],
                    tight=True,
                    spacing=15,
                ),
                width=400,
            ),
            actions=[
                ft.TextButton(
                    "Save & Close",
                    style=ft.ButtonStyle(color=ft.Colors.PRIMARY),
                    on_click=lambda _: controller.close_settings(save=True),
                ),
                ft.TextButton(
                    "Cancel",
                    style=ft.ButtonStyle(color=ft.Colors.GREY_400),
                    on_click=lambda _: controller.close_settings(save=False),
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )

    def _on_random_products_toggled(self, e):
        self.random_products_count.visible = self.random_products_switch.value
        self.dialog.update()

    def get_state(self) -> dict:
        return {
            "agentmail_api_key": self.api_key_field.value,
            "agentmail_inbox_id": self.inbox_id_field.value,
            "sendAfsDirect": _on_off(self.send_afs_direct_switch.value),
            "randomReferenceNumber": _on_off(self.random_ref_switch.value),
            "randomProducts": _on_off(self.random_products_switch.value),
            "randomProductsCount": self.random_products_count.value or "3",
        }
