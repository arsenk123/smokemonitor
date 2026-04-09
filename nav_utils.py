import streamlit as st


def render_page_nav(
    prev_page: str | None = None,
    next_page: str | None = None,
    prev_label: str = "← Назад",
    next_label: str = "Далее →",
    nav_id: str = "default",
) -> None:
    cols = st.columns([1, 1, 4])

    if prev_page:
        prev_key = f"prev_{nav_id}_{prev_page}_{next_page}_{prev_label}".replace("/", "_")
        if cols[0].button(prev_label, use_container_width=True, key=prev_key):
            st.switch_page(prev_page)

    if next_page:
        next_key = f"next_{nav_id}_{prev_page}_{next_page}_{next_label}".replace("/", "_")
        if cols[1].button(next_label, use_container_width=True, key=next_key):
            st.switch_page(next_page)