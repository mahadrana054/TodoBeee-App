import os
from typing import Any

import requests
import streamlit as st


API_BASE_URL = os.getenv("TODOBEEE_API_URL", "http://localhost:8000").rstrip("/")


def api_request(method: str, path: str, payload: dict[str, Any] | None = None) -> requests.Response:
    url = f"{API_BASE_URL}{path}"
    return requests.request(method, url, json=payload, timeout=10)


def fetch_todos() -> list[dict[str, Any]]:
    response = api_request("GET", "/todos/")
    if response.status_code == 404:
        return []
    response.raise_for_status()
    return response.json()


def create_todo(content: str) -> None:
    api_request("POST", "/todos/", {"content": content, "status": False}).raise_for_status()


def update_todo(todo_id: int, content: str, status: bool) -> None:
    api_request("PUT", f"/todos/{todo_id}/", {"id": todo_id, "content": content, "status": status}).raise_for_status()


def delete_todo(todo_id: int) -> None:
    api_request("DELETE", f"/todos/{todo_id}/").raise_for_status()


st.set_page_config(page_title="TODOBeee", page_icon="🐝", layout="centered")

st.title("🐝 TODOBeee")
st.caption("Black & Honey Bee themed task list powered by your FastAPI backend.")

with st.sidebar:
    st.subheader("Settings")
    st.text_input("API Base URL", API_BASE_URL, disabled=True)
    st.write("Set `TODOBEEE_API_URL` to point at your FastAPI service.")
    st.divider()
    st.subheader("Add a task")
    with st.form("add-task"):
        new_task = st.text_input("Task", placeholder="What do you need to do?")
        submitted = st.form_submit_button("Add task")
        if submitted:
            if len(new_task.strip()) < 3:
                st.warning("Task content must be at least 3 characters.")
            else:
                try:
                    create_todo(new_task.strip())
                    st.success("Task added!")
                    st.experimental_user
                except requests.RequestException as exc:
                    st.error(f"Unable to add task: {exc}")

st.divider()

try:
    todos = fetch_todos()
except requests.RequestException as exc:
    st.error(f"Could not reach the backend at {API_BASE_URL}. {exc}")
    st.stop()

if not todos:
    st.info("No tasks yet. Add one from the sidebar.")
else:
    st.subheader("Your tasks")
    for todo in todos:
        todo_id = todo["id"]
        with st.container(border=True):
            cols = st.columns([0.1, 0.6, 0.3])
            with cols[0]:
                updated_status = st.checkbox("Done", value=todo["status"], key=f"status-{todo_id}")
            with cols[1]:
                updated_content = st.text_input(
                    "Task",
                    value=todo["content"],
                    label_visibility="collapsed",
                    key=f"content-{todo_id}",
                )
            with cols[2]:
                update_clicked = st.button("Update", key=f"update-{todo_id}")
                delete_clicked = st.button("Delete", key=f"delete-{todo_id}")

            if update_clicked:
                try:
                    update_todo(todo_id, updated_content.strip(), updated_status)
                    st.success("Task updated.")
                    st.experimental_user
                except requests.RequestException as exc:
                    st.error(f"Unable to update task: {exc}")
            if delete_clicked:
                try:
                    delete_todo(todo_id)
                    st.success("Task deleted.")
                    st.experimental_user
                except requests.RequestException as exc:
                    st.error(f"Unable to delete task: {exc}")