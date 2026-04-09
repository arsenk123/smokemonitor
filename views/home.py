import streamlit as st

from demo_data import DEMO_PROFILES
from nav_utils import render_page_nav
from ui_utils import apply_global_style, render_footer, render_page_header, render_section_header, render_soft_card

apply_global_style()

st.title("Главная")

render_page_header(
    "Сервис мониторинга никотиновой нагрузки",
    "Учебный интерактивный MVP для оценки текущей зависимости, накопленной табачной экспозиции, будущего риска и персональных сценариев изменения поведения.",
    badge="ФКИС",
)

render_section_header(
    "Что умеет приложение",
    "Три ключевых блока, которые можно показать преподавателю как полезную аналитическую систему.",
)

c1, c2, c3 = st.columns(3)

with c1:
    render_soft_card(
        "Аналитический расчёт",
        "Показывает текущую зависимость, историческую экспозицию и ожидаемый прирост нагрузки за 12 месяцев."
    )

with c2:
    render_soft_card(
        "Персональные сценарии",
        "Подбирает индивидуальные сценарии изменения поведения и сравнивает их по практической выгоде."
    )

with c3:
    render_soft_card(
        "Маршрут рекомендаций",
        "Формирует понятный персональный маршрут: что делать сейчас, что контролировать и как двигаться дальше."
    )

render_section_header(
    "Быстрый старт",
    "Можно начать с анкеты или загрузить демонстрационный профиль для мгновенного показа проекта."
)

main1, main2 = st.columns([1.2, 1])

with main1:
    if st.button("Перейти к анкете →", use_container_width=True):
        st.switch_page("views/input_page.py")

with main2:
    if st.session_state.get("user_data"):
        if st.button("Открыть расчёт по текущим данным →", use_container_width=True):
            st.switch_page("views/calc_page.py")

st.markdown("### Демонстрационные профили")

d1, d2, d3 = st.columns(3)

demo_names = list(DEMO_PROFILES.keys())

with d1:
    if st.button(demo_names[0], use_container_width=True):
        st.session_state["user_data"] = DEMO_PROFILES[demo_names[0]].copy()
        st.session_state["show_saved_notice"] = True
        st.switch_page("views/calc_page.py")

with d2:
    if st.button(demo_names[1], use_container_width=True):
        st.session_state["user_data"] = DEMO_PROFILES[demo_names[1]].copy()
        st.session_state["show_saved_notice"] = True
        st.switch_page("views/calc_page.py")

with d3:
    if st.button(demo_names[2], use_container_width=True):
        st.session_state["user_data"] = DEMO_PROFILES[demo_names[2]].copy()
        st.session_state["show_saved_notice"] = True
        st.switch_page("views/calc_page.py")

st.divider()
render_page_nav(
    next_page="views/input_page.py",
    next_label="К анкете →",
    nav_id="home_bottom",
)