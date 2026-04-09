import pandas as pd
import streamlit as st

from nav_utils import render_page_nav
from recommendations_logic import build_recommendation_plan
from ui_utils import apply_global_style, render_footer, render_page_header

st.title("Рекомендации")

user_data = st.session_state.get("user_data")
result = st.session_state.get("calculation_result")
scenarios = st.session_state.get("scenarios")

if not user_data or not result or not scenarios:
    st.warning("Сначала заполните анкету и откройте страницу «Расчёт».")
    render_page_nav(prev_page="views/calc_page.py", prev_label="← К расчёту")
    st.stop()

apply_global_style()

render_page_header(
    "Персональные рекомендации",
    "Индивидуальный маршрут: почему выбран именно этот сценарий, что делать сейчас и как двигаться дальше.",
    badge="Шаг 3 из 3",
)

plan = build_recommendation_plan(user_data, result, scenarios)

render_page_nav(
    prev_page="views/calc_page.py",
    prev_label="← К расчёту",
    nav_id="rec_top",
)

st.subheader(plan["route_title"])
st.caption(plan["route_subtitle"])
st.success(plan["summary"])

if plan["medical_flag"]:
    st.warning(plan["medical_flag"])

best_partial = plan["best_partial"]
quit_scenario = plan["quit_scenario"]

m1, m2, m3, m4 = st.columns(4)

with m1:
    if best_partial:
        current_score = float(result["score"])
        reduction = round(current_score - float(best_partial["Score сейчас"]), 1)
        st.metric("Лучший ближайший шаг", f"-{reduction:.1f} score")
    else:
        st.metric("Лучший ближайший шаг", "—")

with m2:
    if best_partial:
        st.metric(
            "Не будет выкурено за 365 дней",
            f"{best_partial['Сигарет не будет выкурено за 365 дней']:.0f}"
        )
    else:
        st.metric("Не будет выкурено за 365 дней", "—")

with m3:
    if best_partial:
        st.metric(
            "Избежанная экспозиция за 12 мес",
            f"{best_partial['Избежанная экспозиция за 12 мес']:.2f} PY"
        )
    else:
        st.metric("Избежанная экспозиция за 12 мес", "—")

with m4:
    if quit_scenario:
        current_score = float(result["score"])
        quit_reduction = round(current_score - float(quit_scenario["Score сейчас"]), 1)
        st.metric("Максимум при полном отказе", f"-{quit_reduction:.1f} score")
    else:
        st.metric("Максимум при полном отказе", "—")

left, right = st.columns(2)

with left:
    st.markdown("### Почему выбран именно такой маршрут")
    if plan["why_route"]:
        for item in plan["why_route"]:
            st.write(f"• {item}")
    else:
        st.write("• Текущий профиль уже относительно мягкий, поэтому маршрут строится вокруг удержания и профилактики роста нагрузки.")

    st.markdown("### Ближайшие действия")
    for action in plan["immediate_actions"]:
        st.write(f"• {action}")

with right:
    st.markdown("### Поддерживающие меры")
    if plan["support_actions"]:
        for action in plan["support_actions"]:
            st.write(f"• {action}")
    else:
        st.write("• На этом профиле основной упор можно делать на удержание выбранного сценария и регулярный пересчёт score.")

    st.markdown("### Напоминание")
    st.info(
        "Рекомендации в приложении — это учебная маршрутизация для MVP. "
        "Она помогает выбрать следующий шаг, но не заменяет индивидуальную медицинскую консультацию."
    )

st.markdown("### Персональный маршрут на 2–4 недели")
route_df = pd.DataFrame(plan["weekly_route"])
st.dataframe(route_df, hide_index=True, use_container_width=True)

if best_partial:
    st.markdown("### Практический вывод")
    st.write(
        f"Наиболее выгодный ближайший сценарий для этого пользователя — **{best_partial['Сценарий']}**. "
        f"Он уменьшает текущий score до **{best_partial['Score сейчас']:.1f}**, "
        f"снижает повседневную нагрузку и позволяет избежать "
        f"**{best_partial['Сигарет не будет выкурено за 365 дней']:.0f} сигарет** за год."
    )

if quit_scenario:
    st.write(
        f"Полный отказ остаётся сценарием с максимальным эффектом: текущий score при нём равен "
        f"**{quit_scenario['Score сейчас']:.1f}**, а новый прирост экспозиции за 12 месяцев становится **0.00 pack-years**."
    )

st.divider()
render_page_nav(
    prev_page="views/calc_page.py",
    prev_label="← К расчёту",
    nav_id="rec_bottom",
)