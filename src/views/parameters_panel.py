import flet as ft

from views.theme import BORDER, SURFACE, heading, input_border


class _ParameterRow:
    """A checkbox that toggles an editable value (text field or dropdown)."""

    def __init__(self, cfg: dict, options: list[str], on_change):
        enabled = cfg.get("checkbox_value", "off") == "on"
        self.checkbox = ft.Checkbox(label=cfg.get("label", ""), value=enabled, on_change=on_change)

        common = dict(value=cfg.get("value", ""), border=input_border())
        if cfg.get("type") == "combobox":
            self.field = ft.Dropdown(
                options=[ft.DropdownOption(o) for o in options],
                expand=True,
                on_select=on_change,
                **common,
            )
            field_content = ft.Row([self.field])
        else:
            self.field = ft.TextField(on_change=on_change, **common)
            field_content = self.field

        self.field_container = ft.Container(content=field_content, padding=ft.Padding.only(left=25, top=5, bottom=5))
        self.control = ft.Container(
            content=ft.Column([self.checkbox, self.field_container], spacing=0),
            padding=10,
            border_radius=6,
        )
        self._set_enabled(enabled)

    def _set_enabled(self, enabled: bool):
        self.field_container.visible = enabled
        self.control.bgcolor = SURFACE if enabled else None
        self.control.border = ft.Border.all(1, BORDER) if enabled else None

    def get_state(self) -> dict:
        return {
            "checkbox_value": "on" if self.checkbox.value else "off",
            "value": self.field.value,
        }

    def update_view(self, cfg: dict):
        enabled = cfg.get("checkbox_value", "off") == "on"
        self.checkbox.value = enabled
        self.checkbox.disabled = cfg.get("disabled", False)
        self.field.value = cfg.get("value", "")
        self._set_enabled(enabled)


class ParametersPanel:
    """Right panel: every payload parameter, each toggled by a checkbox."""

    def __init__(self, controller, settings: dict, templates: dict, locales: dict, product_templates: dict):
        combo_data = {
            "data_locale": list(locales),
            "data_templates": list(templates),
            "data_product_templates": list(product_templates),
        }
        on_change = lambda _: controller.on_input_changed()

        self.rows = {
            key: _ParameterRow(cfg, combo_data.get(cfg.get("data", ""), []), on_change)
            for key, cfg in settings.items()
        }

        self.control = ft.Column(
            controls=[
                heading("Parameters"),
                ft.Column([row.control for row in self.rows.values()], scroll=ft.ScrollMode.AUTO, expand=True),
            ],
            expand=True,
            spacing=10,
        )

    def get_state(self) -> dict:
        return {key: row.get_state() for key, row in self.rows.items()}

    def update_view(self, settings: dict):
        for key, row in self.rows.items():
            if key in settings:
                row.update_view(settings[key])
