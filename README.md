# Minimal Productivity Todo (Flet)

A clean, minimalist todo app built with Python and Flet.

## Features

- Add tasks with category selection (`work` or `personal`)
- Edit existing tasks
- Delete tasks
- Mark tasks as done with strikethrough styling
- Dark and light mode toggle
- Local persistence using JSON files (tasks survive refresh/restart)
- Mobile-friendly responsive layout (works well in narrow windows)

## Tech Stack

- Python 3.10+
- Flet
- Local file storage (`data/tasks.json`, `data/settings.json`)

## Install

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run (Desktop)

```bash
python main.py
```

## Optional: Run in Browser

```bash
flet run --web main.py
```

## Project Structure

```text
.
├── main.py
├── requirements.txt
├── data/
│   ├── tasks.json
│   └── settings.json
└── src/
	├── models/
	│   └── task.py
	├── storage/
	│   └── json_storage.py
	└── ui/
		├── app_view.py
		└── theme.py
```

## Data Persistence

- Tasks are stored in `data/tasks.json`
- Theme mode is stored in `data/settings.json`
- Files are auto-created on first launch
- If JSON is missing or invalid, the app falls back safely to defaults

## Notes

- The app is desktop-first but responsive for smaller widths.
- No external database is required.