import streamlit as st

st.set_page_config(
    page_title="Nicotine Load Monitor",
    page_icon="🚭",
    layout="wide",
    initial_sidebar_state="expanded",
)

home_page = st.Page(
    "views/home.py",
    title="Главная",
    icon="🏠",
    default=True,
)

input_page = st.Page(
    "views/input_page.py",
    title="Анкета",
    icon="📝",
)

calc_page = st.Page(
    "views/calc_page.py",
    title="Расчёт",
    icon="📊",
)

recommendations_page = st.Page(
    "views/recommendations.py",
    title="Рекомендации",
    icon="💡",
)

pg = st.navigation(
    [home_page, input_page, calc_page, recommendations_page],
    position="sidebar",
    expanded=True,
)

pg.run()