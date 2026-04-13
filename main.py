import flet as ft

from src.ui.app_view import TodoAppView


def main(page: ft.Page) -> None:
    app = TodoAppView(page)
    app.build()


if __name__ == "__main__":
    ft.app(target=main)
