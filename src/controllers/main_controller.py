import string
import threading

import flet as ft

from models.config_manager import ConfigManager
from models.email_service import EmailService
from models.json_validator import validate_json_string
from models.payload_builder import (
    ALL_PRODUCT_FIELDS,
    AUTO_ENABLED_FIELDS,
    PayloadBuilder,
    extract_json_from_html,
    generate_html_payload,
    parse_invitation_type,
    random_string,
)
from views.main_view import MainView
from views.settings_dialog import SettingsDialog
from views.theme import ACCENT
from views.validate_json_dialog import ValidateJsonDialog

SAVE_DEBOUNCE_SECONDS = 0.5

NOTIFICATION_COLORS = {
    "error": ft.Colors.RED_700,
    "success": ft.Colors.GREEN_700,
    "warning": ft.Colors.ORANGE_700,
    "info": ACCENT,
}


class MainController:
    def __init__(self, page: ft.Page):
        self.page = page
        self.config_manager = ConfigManager()
        self.main_view = MainView(self, self.config_manager.get_config())

        self._save_timer: threading.Timer | None = None

        # Render the initial state, then remember the invitation type so that
        # product fields are only auto-toggled when the user actually changes it.
        self._sync_and_rebuild()
        self._last_invitation_type = self.main_view.menu_view.get_state()["invitation_type"]

    def run(self):
        self.page.window.prevent_close = True
        self.page.window.on_event = self._on_window_event
        self.page.add(self.main_view.control)

    # --- Lifecycle ---

    async def _on_window_event(self, e: ft.WindowEvent):
        if e.type == ft.WindowEventType.CLOSE:
            self.save_now()
            await self.page.window.destroy()

    def save_now(self):
        """Pull the latest UI state and save it synchronously (used on shutdown)."""
        self._cancel_pending_save()
        try:
            data = self.config_manager.get_config()
            self._pull_view_state(data)
            self.config_manager.save_config(data)
        except Exception as e:
            print(f"Error during final save: {e}")

    # --- Controller actions (triggered by views) ---

    def on_input_changed(self, extra_config: dict | None = None):
        """Rebuild state by pulling data from the views, apply rules, re-render."""
        data = self.config_manager.get_config()
        config = data.setdefault("config", {})
        settings = data.get("settings", {})

        self._pull_view_state(data)
        if extra_config:
            config.update(extra_config)

        if config.get("randomReferenceNumber") == "on" and "referenceId" in settings:
            settings["referenceId"]["value"] = random_string(string.ascii_uppercase + string.digits, 20)

        invitation_type = config.get("invitation_type")
        if invitation_type != self._last_invitation_type:
            self._apply_invitation_type_defaults(settings, invitation_type)
            self._last_invitation_type = invitation_type

        if "recipientEmail" in settings:
            direct = config.get("sendAfsDirect") == "on"
            settings["recipientEmail"]["disabled"] = direct
            if direct:
                # In direct mode, recipientEmail is required to be in the JSON
                settings["recipientEmail"]["checkbox_value"] = "on"

        self._sync_and_rebuild()

    # --- Settings dialog ---

    def open_settings(self):
        self._settings_dialog = SettingsDialog(self, self.config_manager.get_config().get("config", {}))
        self.page.show_dialog(self._settings_dialog.dialog)

    def close_settings(self, save: bool):
        self.page.pop_dialog()
        if save:
            self.on_input_changed(extra_config=self._settings_dialog.get_state())

    # --- JSON validator dialog ---

    def open_validate_json(self):
        json_str = extract_json_from_html(self.main_view.email_view.get_content())
        self.page.show_dialog(ValidateJsonDialog(self, json_str).dialog)

    def close_dialog(self):
        self.page.pop_dialog()

    @staticmethod
    def validate_json(json_str: str) -> tuple[bool, str]:
        return validate_json_string(json_str)

    # --- Email ---

    def send_email(self):
        self.on_input_changed()

        data = self.config_manager.get_config()
        config = data.get("config", {})
        settings = data.get("settings", {})

        missing = self._missing_send_requirements(config, settings)
        if missing:
            self.show_notification(
                "Cannot send email. The following required values are missing or empty:\n\n• " + "\n• ".join(missing),
                level="warning",
            )
            return

        email_service = EmailService(
            config_data=config,
            settings=settings,
            html_payload=self.main_view.email_view.get_content(),
        )
        if email_service.send_email():
            self.show_notification("Email sent successfully!", level="success")
        else:
            self.show_notification(
                "Failed to send the email.\nCheck your AgentMail API Key and Inbox ID in Settings, "
                "and review the console for details.",
                level="error",
            )

    @staticmethod
    def _missing_send_requirements(config: dict, settings: dict) -> list[str]:
        missing = []
        if not config.get("agentmail_api_key", "").strip():
            missing.append("AgentMail API Key (open Settings)")
        if not config.get("agentmail_inbox_id", "").strip():
            missing.append("AgentMail Inbox ID (open Settings)")
        if not config.get("afs_email", "").strip():
            missing.append("AFS Email")
        if config.get("sendAfsDirect") != "on":
            if not settings.get("recipientEmail", {}).get("value", "").strip():
                missing.append("Recipient Email (enable it in the settings panel)")
        return missing

    def show_notification(self, message: str, level: str = "info"):
        self.page.show_dialog(
            ft.SnackBar(
                content=ft.Text(message, color=ft.Colors.WHITE),
                bgcolor=NOTIFICATION_COLORS.get(level, ACCENT),
                action="OK",
            )
        )

    # --- Internal helpers ---

    def _pull_view_state(self, data: dict):
        """Copy the current state of the main panels into the config data."""
        config = data.setdefault("config", {})
        settings = data.get("settings", {})

        config.update(self.main_view.menu_view.get_state())

        for key, state in self.main_view.settings_view.get_state().items():
            if key in settings:
                settings[key].update(state)

    @staticmethod
    def _apply_invitation_type_defaults(settings: dict, invitation_type: str):
        """Reset product fields and enable the ones relevant to the chosen invitation type."""
        enabled = AUTO_ENABLED_FIELDS.get(parse_invitation_type(invitation_type), [])
        for field in ALL_PRODUCT_FIELDS:
            if field in settings:
                settings[field]["checkbox_value"] = "on" if field in enabled else "off"

    def _sync_and_rebuild(self):
        """Rebuild the payload from the model, schedule a save and re-render the views."""
        data = self.config_manager.get_config()

        builder = PayloadBuilder(
            payload_type=parse_invitation_type(data["config"].get("invitation_type")),
            templates=data.get("templates", {}),
            product_templates=data.get("productTemplates", {}),
            settings=data.get("settings", {}),
            config=data.get("config", {}),
        )
        data.setdefault("payload", {})["html"] = generate_html_payload(builder.build())

        self._schedule_save(data)
        self.main_view.update_components(data)
        self.page.update()

    def _schedule_save(self, data: dict):
        self._cancel_pending_save()
        self._save_timer = threading.Timer(SAVE_DEBOUNCE_SECONDS, self.config_manager.save_config, args=(data,))
        self._save_timer.daemon = True
        self._save_timer.start()

    def _cancel_pending_save(self):
        if self._save_timer:
            self._save_timer.cancel()
            self._save_timer = None
