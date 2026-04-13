from __future__ import annotations

from datetime import datetime, timezone

import flet as ft

from src.models.task import Task
from src.storage.json_storage import JsonStorage
from src.ui.theme import palette_for


class TodoAppView:
    def __init__(self, page: ft.Page) -> None:
        self.page = page
        self.storage = JsonStorage()

        self.tasks: list[Task] = []
        self.theme_mode = "light"
        self.editing_task_id: str | None = None

        self.title_input = ft.TextField(
            hint_text="Add a task...",
            border_radius=12,
            dense=True,
            autofocus=True,
            expand=True,
            on_submit=self.on_add_task,
        )
        self.category_dropdown = ft.Dropdown(
            value="personal",
            width=130,
            dense=True,
            border_radius=12,
            options=[
                ft.dropdown.Option("personal", "Personal"),
                ft.dropdown.Option("work", "Work"),
            ],
        )
        self.tasks_list = ft.ListView(spacing=10, expand=True, auto_scroll=False)

        self.edit_title_input = ft.TextField(label="Task", autofocus=True)
        self.edit_category_dropdown = ft.Dropdown(
            label="Category",
            value="personal",
            options=[
                ft.dropdown.Option("personal", "Personal"),
                ft.dropdown.Option("work", "Work"),
            ],
        )
        self.edit_dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Edit task"),
            content=ft.Column(
                controls=[self.edit_title_input, self.edit_category_dropdown],
                tight=True,
                spacing=12,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=self.close_edit_dialog),
                ft.FilledButton("Save", on_click=self.save_edit_task),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )

        self.theme_toggle_button = ft.IconButton(on_click=self.toggle_theme)
        self.main_panel = ft.Container()
        self.page.on_resize = self.on_resize

    def build(self) -> None:
        self.page.title = "Minimal Todo"
        self.page.padding = 18
        self.page.scroll = ft.ScrollMode.ADAPTIVE
        self.page.window_min_width = 360
        self.page.window_min_height = 520

        self._load_state()
        self._apply_theme()
        self._build_layout()
        self.refresh_tasks()

    def _load_state(self) -> None:
        tasks_payload = self.storage.load_tasks()
        self.tasks = [Task.from_dict(item) for item in tasks_payload if isinstance(item, dict)]

        settings = self.storage.load_settings()
        mode = settings.get("theme", "light")
        self.theme_mode = "dark" if mode == "dark" else "light"

    def _save_tasks(self) -> None:
        self.storage.save_tasks([task.to_dict() for task in self.tasks])

    def _save_settings(self) -> None:
        self.storage.save_settings({"theme": self.theme_mode})

    def _build_layout(self) -> None:
        input_row = ft.ResponsiveRow(
            controls=[
                ft.Container(self.title_input, col={"xs": 12, "md": 8}),
                ft.Container(self.category_dropdown, col={"xs": 8, "md": 2}),
                ft.Container(
                    ft.FilledButton("Add", icon=ft.icons.ADD, on_click=self.on_add_task),
                    col={"xs": 4, "md": 2},
                ),
            ],
            run_spacing=8,
            spacing=8,
        )

        header = ft.Row(
            controls=[
                ft.Text("Tasks", size=28, weight=ft.FontWeight.W_700),
                ft.Container(expand=True),
                self.theme_toggle_button,
            ],
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

        body = ft.Column(
            controls=[
                header,
                ft.Text("A clean focus list for work and personal life.", size=13),
                input_row,
                ft.Container(height=6),
                ft.Container(content=self.tasks_list, expand=True),
            ],
            spacing=8,
            expand=True,
        )

        self.main_panel = ft.Container(
            border_radius=22,
            padding=20,
            content=body,
            height=min(max((self.page.height or 720) - 36, 500), 900),
            animate=ft.Animation(200, ft.AnimationCurve.EASE_OUT),
        )

        self.page.add(
            ft.Row(
                controls=[
                    ft.Container(expand=True),
                    self.main_panel,
                    ft.Container(expand=True),
                ],
                vertical_alignment=ft.CrossAxisAlignment.START,
                expand=True,
            )
        )
        self._resize_main_panel()

    def _resize_main_panel(self) -> None:
        width = self.page.width if self.page.width else 900
        height = self.page.height if self.page.height else 720
        self.main_panel.width = min(max(width - 24, 320), 760)
        self.main_panel.height = min(max(height - 36, 500), 900)

    def _apply_theme(self) -> None:
        dark = self.theme_mode == "dark"
        self.page.theme_mode = ft.ThemeMode.DARK if dark else ft.ThemeMode.LIGHT

        colors = palette_for(self.theme_mode)
        self.page.bgcolor = colors["bg"]
        self.main_panel.bgcolor = colors["surface"]
        self.main_panel.border = ft.border.all(1, colors["border"])

        self.theme_toggle_button.icon = ft.icons.LIGHT_MODE if dark else ft.icons.DARK_MODE
        self.theme_toggle_button.icon_color = colors["text"]
        self.title_input.text_style = ft.TextStyle(color=colors["text"])
        self.title_input.bgcolor = colors["bg"]
        self.category_dropdown.bgcolor = colors["bg"]

    def _task_row(self, task: Task) -> ft.Control:
        colors = palette_for(self.theme_mode)
        label_color = colors["work"] if task.category == "work" else colors["personal"]

        title_style = ft.TextStyle(
            size=16,
            color=colors["muted_text"] if task.is_done else colors["text"],
            decoration=ft.TextDecoration.LINE_THROUGH if task.is_done else ft.TextDecoration.NONE,
        )

        created_local = self._format_date(task.updated_at)

        return ft.Container(
            border_radius=14,
            border=ft.border.all(1, colors["border"]),
            padding=12,
            bgcolor=colors["bg"],
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Checkbox(
                                value=task.is_done,
                                on_change=lambda e, task_id=task.id: self.toggle_done(task_id, e),
                            ),
                            ft.Container(ft.Text(task.title, style=title_style), expand=True),
                            ft.Container(
                                content=ft.Text(task.category.capitalize(), size=11, color=label_color),
                                padding=ft.padding.symmetric(horizontal=8, vertical=5),
                                border_radius=10,
                                bgcolor=colors["surface"],
                            ),
                        ],
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    ft.Row(
                        controls=[
                            ft.Text(f"Updated {created_local}", size=11, color=colors["muted_text"]),
                            ft.Container(expand=True),
                            ft.IconButton(
                                icon=ft.icons.EDIT_OUTLINED,
                                icon_size=18,
                                tooltip="Edit",
                                on_click=lambda e, task_id=task.id: self.open_edit_dialog(task_id),
                            ),
                            ft.IconButton(
                                icon=ft.icons.DELETE_OUTLINE,
                                icon_color=colors["danger"],
                                icon_size=18,
                                tooltip="Delete",
                                on_click=lambda e, task_id=task.id: self.delete_task(task_id),
                            ),
                        ]
                    ),
                ],
                spacing=0,
            ),
        )

    def refresh_tasks(self) -> None:
        sorted_tasks = sorted(self.tasks, key=lambda item: item.updated_at, reverse=True)
        if not sorted_tasks:
            colors = palette_for(self.theme_mode)
            self.tasks_list.controls = [
                ft.Container(
                    border_radius=16,
                    border=ft.border.all(1, colors["border"]),
                    bgcolor=colors["bg"],
                    padding=20,
                    content=ft.Text("No tasks yet. Add one to get started.", color=colors["muted_text"]),
                )
            ]
        else:
            self.tasks_list.controls = [self._task_row(task) for task in sorted_tasks]

        self._apply_theme()
        self.page.update()

    def on_add_task(self, _e: ft.ControlEvent) -> None:
        title = self.title_input.value.strip() if self.title_input.value else ""
        if not title:
            self.page.snack_bar = ft.SnackBar(ft.Text("Task title cannot be empty."))
            self.page.snack_bar.open = True
            self.page.update()
            return

        category = self.category_dropdown.value or "personal"
        new_task = Task.create(title=title, category=category)
        self.tasks.append(new_task)
        self._save_tasks()

        self.title_input.value = ""
        self.category_dropdown.value = "personal"
        self.refresh_tasks()

    def toggle_done(self, task_id: str, e: ft.ControlEvent) -> None:
        is_done = bool(e.control.value)
        for task in self.tasks:
            if task.id == task_id:
                task.is_done = is_done
                task.updated_at = datetime.now(timezone.utc).isoformat()
                break
        self._save_tasks()
        self.refresh_tasks()

    def delete_task(self, task_id: str) -> None:
        self.tasks = [task for task in self.tasks if task.id != task_id]
        self._save_tasks()
        self.refresh_tasks()

    def open_edit_dialog(self, task_id: str) -> None:
        task = self._find_task(task_id)
        if not task:
            return

        self.editing_task_id = task.id
        self.edit_title_input.value = task.title
        self.edit_category_dropdown.value = task.category

        self.page.dialog = self.edit_dialog
        self.edit_dialog.open = True
        self.page.update()

    def close_edit_dialog(self, _e: ft.ControlEvent) -> None:
        self.edit_dialog.open = False
        self.page.update()

    def save_edit_task(self, _e: ft.ControlEvent) -> None:
        if not self.editing_task_id:
            return

        title = self.edit_title_input.value.strip() if self.edit_title_input.value else ""
        if not title:
            self.page.snack_bar = ft.SnackBar(ft.Text("Task title cannot be empty."))
            self.page.snack_bar.open = True
            self.page.update()
            return

        category = self.edit_category_dropdown.value or "personal"
        task = self._find_task(self.editing_task_id)
        if task:
            task.title = title
            task.category = category
            task.updated_at = datetime.now(timezone.utc).isoformat()

        self._save_tasks()
        self.edit_dialog.open = False
        self.refresh_tasks()

    def toggle_theme(self, _e: ft.ControlEvent) -> None:
        self.theme_mode = "light" if self.theme_mode == "dark" else "dark"
        self._save_settings()
        self.refresh_tasks()

    def on_resize(self, _e: ft.ControlEvent) -> None:
        self._resize_main_panel()
        self.page.update()

    def _find_task(self, task_id: str) -> Task | None:
        for task in self.tasks:
            if task.id == task_id:
                return task
        return None

    def _format_date(self, value: str) -> str:
        try:
            parsed = datetime.fromisoformat(value)
            return parsed.astimezone().strftime("%Y-%m-%d %H:%M")
        except ValueError:
            return "just now"
