"""Shared colour palette and styling helpers for all views."""

import flet as ft

PAGE_BG = "#010409"   # GitHub dark background
SURFACE = "#0D1117"   # Panel / input background
BORDER = "#30363D"    # Panel / input border
ACCENT = "#90CAF9"    # Primary accent (theme seed)
SUCCESS = "#238636"   # GitHub primary green

MONOSPACE = ft.TextStyle(font_family="monospace", size=12)


def input_border(color: str = BORDER, focused: str = ACCENT) -> dict:
    """Outlined input border with a highlight colour when focused."""
    return {
        ft.ControlState.DEFAULT: ft.OutlineInputBorder(side=ft.BorderSide(1, color)),
        ft.ControlState.FOCUSED: ft.OutlineInputBorder(side=ft.BorderSide(2, focused)),
    }


def heading(text: str, size: int = 24) -> ft.Text:
    return ft.Text(text, size=size, weight=ft.FontWeight.BOLD, color=ft.Colors.PRIMARY)


def outlined_button_style(color=ft.Colors.PRIMARY) -> ft.ButtonStyle:
    return ft.ButtonStyle(
        color=color,
        bgcolor=ft.Colors.TRANSPARENT,
        side=ft.BorderSide(1, BORDER),
        shape=ft.RoundedRectangleBorder(radius=6),
    )


def panel(content: ft.Control, expand: int | bool = True, radius: int = 6, padding: int = 20) -> ft.Container:
    """A bordered dark surface, used for the main panels and text areas."""
    return ft.Container(
        content=content,
        padding=padding,
        border=ft.Border.all(1, BORDER),
        border_radius=radius,
        bgcolor=SURFACE,
        expand=expand,
    )
