import flet as ft
import sqlite3
from datetime import datetime

def init_db():
    conn = sqlite3.connect("todo.db", check_same_thread=False)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT, 
            task TEXT, 
            date TEXT
        )
    """)
    conn.commit()
    return conn

def main(page: ft.Page):
    page.title = "Добавть с SQLite"
    page.theme_mode = ft.ThemeMode.DARK
    page.window_width = 450
    page.window_height = 600
    
    db_conn = init_db()
    cursor = db_conn.cursor()

    def add_clicked(e):
        if not new_task.value: return
        timestamp = datetime.now().strftime("%d.%m.%Y %H:%M")
        
        cursor.execute("INSERT INTO tasks (task, date) VALUES (?, ?)", (new_task.value, timestamp))
        db_conn.commit()
        
        new_task.value = ""
        render_tasks()
        page.update()

    def delete_task(task_id):
        cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        db_conn.commit()
        render_tasks()
        page.update()

    def render_tasks():
        tasks_view.controls.clear()
        cursor.execute("SELECT * FROM tasks")
        for row in cursor.fetchall():
            tid, text, date = row
            tasks_view.controls.append(
                ft.ListTile(
                    title=ft.Text(text),
                    subtitle=ft.Text(f"Добавлено: {date}", size=11, color="grey"),
                    trailing=ft.ElevatedButton(
                        "Удалить",
                        color="white",
                        bgcolor="red700",
                        on_click=lambda e, i=tid: delete_task(i)
                    )
                )
            )
        page.update()

    new_task = ft.TextField(hint_text="Введите задачу", expand=True)
    tasks_view = ft.Column()

    page.add(
        ft.Text("Мой список задач", size=25, weight="bold"),
        ft.Row([new_task, ft.FloatingActionButton(icon=ft.Icons.ADD, on_click=add_clicked)]),
        ft.Divider(),
        tasks_view
    )
    render_tasks()

ft.app(target=main)