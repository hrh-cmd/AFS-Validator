import string
import threading

import flet as ft

from models.config_manager import ConfigManager
from models.payload_builder import (
    ALL_PRODUCT_FIELDS,
    AUTO_ENABLED_FIELDS,
    PayloadBuilder,
    extract_json_from_html,
    generate_html_payload,
    parse_invitation_type,
    random_string,
)
from models.email_service import EmailService
from models.json_validator import validate_json_string

from views.flet_view import FletView
from views.theme import ACCENT

SETTINGS_WINDOW_KEYS = (
    "agentmail_api_key",
    "agentmail_inbox_id",
    "sendAfsDirect",
    "randomReferenceNumber",
    "randomProducts",
    "randomProductsCount",
)

NOTIFICATION_COLORS = {
    "error": ft.colors.RED_700,
    "success": ft.colors.GREEN_700,
    "warning": ft.colors.ORANGE_700,
    "info": ACCENT,
}

class MainController:
    def __init__(self, page: ft.Page):
        self.page = page
        # 1. Initialize Model layer
        self.config_manager = ConfigManager()
        
        # 2. Initialize View layer
        self.main_view = FletView(self.page, self, self.config_manager)
        
        # Transient sub-views (repurposed for Flet as Dialogs/Views)
        self.settings_window = None
        self.validate_json_window = None
        
        # State tracking for auto-toggles
        self._last_invitation_type = None
        self._save_timer = None

        # Build initial payload to ensure preview is right
        self._sync_and_rebuild()

    def run(self):
        # In Flet, the "run" logic is handled by flet.app(target=...)
        # We just need to add the view to the page.
        self.page.add(self.main_view)
        # Ensure the main view takes up all available space
        self.main_view.expand = True
        self.page.update()

    def on_closing(self):
        """Handle clean application shutdown."""
        # 1. Cancel any pending saves
        self._cancel_pending_save()

        # 2. Ensure latest UI state is pulled into the model and saved synchronously
        try:
            data = self.config_manager.get_config()
            self._pull_view_state(data)
            self.config_manager.save_config(data)
        except Exception as e:
            print(f"Error during final save: {e}")

        self.page.window_close()

    # --- Controller Actions (Triggered by Views) ---

    def on_input_changed(self):
        """Pull API implementation: Rebuild state by pulling data from views"""
        data = self.config_manager.get_config()
        config = data.get("config", {})
        settings = data.get("settings", {})

        # 1. Pull data from all active views
        self._pull_view_state(data)
        if self.settings_window:
            sw_state = self.settings_window.get_state()
            for key in SETTINGS_WINDOW_KEYS:
                config[key] = sw_state[key]

        # 2. Business Logic Execution

        # Generate random ref number if toggled on
        if config.get("randomReferenceNumber") == "on" and "referenceId" in settings:
            settings["referenceId"]["value"] = random_string(string.ascii_uppercase + string.digits, 20)

        # --- Auto-Toggle logic for Invitation Types ---
        current_invitation_type = config.get("invitation_type")
        if current_invitation_type != self._last_invitation_type:
            self._apply_invitation_type_defaults(settings, current_invitation_type)
            self._last_invitation_type = current_invitation_type

        # --- Handle Send AFS Direct toggle ---
        if "recipientEmail" in settings:
            if config.get("sendAfsDirect") == "on":
                # In direct mode, recipientEmail is required to be in the JSON
                settings["recipientEmail"]["checkbox_value"] = "on"
                settings["recipientEmail"]["disabled"] = True
            else:
                settings["recipientEmail"]["disabled"] = False
                
        # 3. Synchronize payload construction and save
        self._sync_and_rebuild()

    # --- Internal helpers ---

    def _pull_view_state(self, data: dict):
        """Copy the current state of the main panels into the config data."""
        config = data.setdefault("config", {})
        settings = data.get("settings", {})

        menu_state = self.main_view.menu_view.get_state()
        config["afs_email"] = menu_state["afs_email"]
        config["invitation_type"] = menu_state["invitation_type"]

        for key, val_dict in self.main_view.settings_view.get_state().items():
            if key in settings:
                settings[key]["checkbox_value"] = val_dict["checkbox_value"]
                settings[key]["value"] = val_dict["value"]

    @staticmethod
    def _apply_invitation_type_defaults(settings: dict, invitation_type: str):
        """Reset product fields and enable the ones relevant to the chosen invitation type."""
        enabled = AUTO_ENABLED_FIELDS.get(parse_invitation_type(invitation_type), [])
        for field in ALL_PRODUCT_FIELDS:
            if field in settings:
                settings[field]["checkbox_value"] = "on" if field in enabled else "off"

    def _cancel_pending_save(self):
        if self._save_timer:
            self._save_timer.cancel()
            self._save_timer = None

    def _sync_and_rebuild(self):
        """Rebuild constraints and payload based on current internal model data"""
        data = self.config_manager.get_config()
        
        payload_type = parse_invitation_type(data["config"]["invitation_type"])
        
        builder = PayloadBuilder(
            payload_type=payload_type,
            templates=data.get("templates", {}),
            product_templates=data.get("productTemplates", {}),
            settings=data.get("settings", {}),
            config=data.get("config", {}),
        )
        
        payload_dict = builder.build()
        html_content = generate_html_payload(payload_dict)
        
        data.setdefault("payload", {})["html"] = html_content
        
        # Debounced save to disk using threading.Timer
        self._cancel_pending_save()
        self._save_timer = threading.Timer(0.5, lambda: self.config_manager.save_config(data))
        self._save_timer.start()
        
        # Update View to reflect new model state
        self.main_view.update_components(data)


    # --- Settings Window ---

    def open_settings(self):
        # In Flet, we could use an AlertDialog or a new View
        # For simplicity, let's use an AlertDialog with the settings content
        from views.flet_settings_window import FletSettingsWindow
        if not self.settings_window:
            data = self.config_manager.get_config()
            self.settings_window = FletSettingsWindow(self.page, self, data.get("config", {}), data.get("settings", {}))
        
        self.page.dialog = self.settings_window.get_dialog()
        self.page.dialog.open = True
        self.page.update()

    def close_settings(self):
        self.on_input_changed()
        self.settings_window = None
        if self.page.dialog:
            self.page.dialog.open = False
        self.page.update()

    # --- JSON Validator Window ---

    def open_validate_json(self):
        from views.flet_validate_json_window import FletValidateJsonWindow
        if not self.validate_json_window:
            self.validate_json_window = FletValidateJsonWindow(self.page, self)
            html_content = self.main_view.email_view.get_content()
            self.validate_json_window.set_json_content(extract_json_from_html(html_content))
        
        self.page.dialog = self.validate_json_window.get_dialog()
        self.page.dialog.open = True
        self.page.update()

    def close_validate_json(self):
        self.validate_json_window = None
        if self.page.dialog:
            self.page.dialog.open = False
        self.page.update()

    def validate_json(self, json_str: str) -> tuple[bool, str]:
        """Validate a JSON string using the model layer."""
        return validate_json_string(json_str)

    # --- Email Execution ---

    def send_email(self):
        # Force a sync before sending just in case
        self.on_input_changed()
        
        data = self.config_manager.get_config()
        config = data.get("config", {})
        settings = data.get("settings", {})

        # --- Validate required settings before attempting send ---
        missing = []
        if not config.get("agentmail_api_key", "").strip():
            missing.append("AgentMail API Key (open Settings)")
        if not config.get("agentmail_inbox_id", "").strip():
            missing.append("AgentMail Inbox ID (open Settings)")
        if not config.get("afs_email", "").strip():
            missing.append("AFS Email")
        if config.get("sendAfsDirect") != "on":
            recipient = settings.get("recipientEmail", {}).get("value", "").strip()
            if not recipient:
                missing.append("Recipient Email (enable it in the settings panel)")

        if missing:
            self.show_notification(
                "Cannot send email. The following required values are missing or empty:\n\n• " + "\n• ".join(missing),
                level="warning"
            )
            return

        email_service = EmailService(
            config_data=config,
            settings=settings,
            html_payload=self.main_view.email_view.get_content()
        )
        success = email_service.send_email()

        if success:
            self.show_notification("Email sent successfully!", level="success")
        else:
            self.show_notification(
                "Failed to send the email.\nCheck your AgentMail API Key and Inbox ID in Settings, and review the console for details.",
                level="error"
            )

    def show_notification(self, message: str, level: str = "info"):
        """Show a Flet-native notification using SnackBar."""
        self.page.snack_bar = ft.SnackBar(
            content=ft.Text(message, color=ft.colors.WHITE),
            bgcolor=NOTIFICATION_COLORS.get(level, ACCENT),
            action="OK",
        )
        self.page.snack_bar.open = True
        self.page.update()
