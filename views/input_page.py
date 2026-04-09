import streamlit as st

from demo_data import DEMO_PROFILES
from nav_utils import render_page_nav
from ui_utils import apply_global_style, render_footer, render_page_header, render_section_header

apply_global_style()

existing = st.session_state.get("user_data", {})

st.title("Анкета пользователя")

render_page_header(
    "Анкета пользователя",
    "Заполните данные для расчёта никотиновой нагрузки, сценариев изменения поведения и персональных рекомендаций.",
    badge="Шаг 1 из 3",
)

st.info(
    "Научное ядро расчёта опирается на HSI и pack-years. "
    "Дополнительные параметры используются в персональных рекомендациях."
)

render_section_header(
    "Быстрая загрузка демонстрационных данных",
    "(для демонстрации)"
)

d1, d2, d3 = st.columns(3)
demo_names = list(DEMO_PROFILES.keys())

with d1:
    if st.button(f"Загрузить: {demo_names[0]}", use_container_width=True):
        st.session_state["user_data"] = DEMO_PROFILES[demo_names[0]].copy()
        st.session_state["show_saved_notice"] = True
        st.switch_page("views/calc_page.py")

with d2:
    if st.button(f"Загрузить: {demo_names[1]}", use_container_width=True):
        st.session_state["user_data"] = DEMO_PROFILES[demo_names[1]].copy()
        st.session_state["show_saved_notice"] = True
        st.switch_page("views/calc_page.py")

with d3:
    if st.button(f"Загрузить: {demo_names[2]}", use_container_width=True):
        st.session_state["user_data"] = DEMO_PROFILES[demo_names[2]].copy()
        st.session_state["show_saved_notice"] = True
        st.switch_page("views/calc_page.py")

render_section_header(
    "Основная форма",
    "После сохранения приложение сразу переведёт на страницу расчёта."
)

with st.form("user_input_form"):
    col1, col2 = st.columns(2)

    with col1:
        name = st.text_input(
            "Имя или идентификатор пользователя *",
            value=existing.get("name", ""),
            placeholder="Например: Пациент 1",
        )
        age = st.number_input(
            "Возраст",
            min_value=10,
            max_value=100,
            value=int(existing.get("age", 20)),
            step=1,
        )
        sex = st.selectbox(
            "Пол",
            ["Мужской", "Женский"],
            index=0 if existing.get("sex", "Мужской") == "Мужской" else 1,
        )
        smoking_years = st.number_input(
            "Стаж курения (лет)",
            min_value=0.0,
            max_value=80.0,
            value=float(existing.get("smoking_years", 0.5)),
            step=0.1,
        )
        cigarettes_per_day = st.number_input(
            "Сигарет в день",
            min_value=0.0,
            max_value=100.0,
            value=float(existing.get("cigarettes_per_day", 5.0)),
            step=0.5,
        )
        first_cigarette_minutes = st.number_input(
            "Через сколько минут после пробуждения первая сигарета",
            min_value=0,
            max_value=300,
            value=int(existing.get("first_cigarette_minutes", 30)),
            step=1,
        )

    with col2:
        nicotine_strength = st.slider(
            "Субъективно ощущаемая крепость сигарет",
            min_value=1,
            max_value=10,
            value=int(existing.get("nicotine_strength", 5)),
            help="Самооценка пользователя. Не входит в научное ядро расчёта, но используется в персональных рекомендациях.",
        )
        craving_level = st.slider(
            "Уровень тяги к курению",
            min_value=0,
            max_value=10,
            value=int(existing.get("craving_level", 5)),
        )
        physical_activity = st.selectbox(
            "Физическая активность",
            ["Низкая", "Средняя", "Высокая"],
            index=["Низкая", "Средняя", "Высокая"].index(existing.get("physical_activity", "Средняя")),
        )
        sleep_hours = st.number_input(
            "Средняя продолжительность сна (часов)",
            min_value=0.0,
            max_value=24.0,
            value=float(existing.get("sleep_hours", 7.0)),
            step=0.5,
        )
        stress_level = st.slider(
            "Уровень стресса",
            min_value=0,
            max_value=10,
            value=int(existing.get("stress_level", 5)),
        )
        goal = st.selectbox(
            "Цель пользователя",
            ["Снизить потребление", "Бросить курить", "Просто оценить нагрузку"],
            index=["Снизить потребление", "Бросить курить", "Просто оценить нагрузку"].index(
                existing.get("goal", "Снизить потребление")
            ),
        )

    submitted = st.form_submit_button("Рассчитать и перейти →")

if submitted:
    if not name.strip():
        st.error("Поле имени/идентификатора нельзя оставлять пустым.")
    else:
        st.session_state["user_data"] = {
            "name": name.strip(),
            "age": age,
            "sex": sex,
            "smoking_years": smoking_years,
            "cigarettes_per_day": cigarettes_per_day,
            "first_cigarette_minutes": first_cigarette_minutes,
            "nicotine_strength": nicotine_strength,
            "craving_level": craving_level,
            "physical_activity": physical_activity,
            "sleep_hours": sleep_hours,
            "stress_level": stress_level,
            "goal": goal,
        }
        st.session_state["show_saved_notice"] = True
        st.switch_page("views/calc_page.py")

st.divider()
render_page_nav(
    prev_page="views/home.py",
    next_page="views/calc_page.py",
    prev_label="← Главная",
    next_label="К расчёту →",
    nav_id="input_bottom",
)