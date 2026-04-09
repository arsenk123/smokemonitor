import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from calculations import (
    build_monthly_projection,
    build_scenarios,
    calculate_nicotine_load,
    get_cpd_points,
    get_next_cpd_target,
    get_next_ttfc_target,
    get_ttfc_points,
)
from nav_utils import render_page_nav
from nav_utils import render_page_nav
from ui_utils import apply_global_style, render_footer, render_page_header

st.title("Расчёт")

user_data = st.session_state.get("user_data")

if not user_data:
    st.warning("Сначала заполните анкету на странице «Анкета».")
    render_page_nav(prev_page="views/input_page.py", prev_label="← К анкете")
    st.stop()


apply_global_style()

render_page_header(
    "Расчёт никотиновой нагрузки",
    "Аналитическая панель: текущая зависимость, историческая экспозиция, будущий риск и персонализированные сценарии.",
    badge="Шаг 2 из 3",
)

# -------------------------------------------------
# Расчёт
# -------------------------------------------------
result = calculate_nicotine_load(user_data)
scenarios = build_scenarios(user_data)

st.session_state["calculation_result"] = result
st.session_state["scenarios"] = scenarios

if st.session_state.pop("show_saved_notice", False):
    st.success("Данные сохранены. Расчёт и сценарии обновлены.")

current_score = float(result["score"])
dependence_now = float(result["dependence_now"])
historical_burden = float(result["historical_burden"])
future_burden_12m = float(result["future_burden_12m"])
historical_pack_years = float(result["pack_years"])
annual_pack_year_gain = float(result["annual_pack_year_gain"])
cigarettes_per_day = float(result["details"]["cigarettes_per_day"])
first_cigarette_minutes = int(result["details"]["first_cigarette_minutes"])


# -------------------------------------------------
# Хелперы
# -------------------------------------------------
def score_status(score_value: float) -> tuple[str, str]:
    if score_value < 20:
        return "Низкая нагрузка", "success"
    if score_value < 40:
        return "Умеренная нагрузка", "info"
    if score_value < 60:
        return "Выраженная нагрузка", "warning"
    return "Высокая / очень высокая нагрузка", "error"


def info_box(text: str, kind: str = "info") -> None:
    if kind == "success":
        st.success(text)
    elif kind == "warning":
        st.warning(text)
    elif kind == "error":
        st.error(text)
    else:
        st.info(text)


def build_waterfall_chart(
    dependence_now_value: float,
    historical_burden_value: float,
    future_burden_value: float,
    total_score_value: float,
):
    fig = go.Figure(
        go.Waterfall(
            orientation="v",
            measure=["relative", "relative", "relative", "total"],
            x=[
                "Текущая зависимость",
                "Историческая экспозиция",
                "Будущая экспозиция\nза 12 мес",
                "Итоговый score",
            ],
            text=[
                f"{dependence_now_value:.1f}",
                f"{historical_burden_value:.1f}",
                f"{future_burden_value:.1f}",
                f"{total_score_value:.1f}",
            ],
            textposition="outside",
            y=[
                dependence_now_value,
                historical_burden_value,
                future_burden_value,
                0,
            ],
            connector={"line": {"color": "rgba(80,80,80,0.4)"}},
        )
    )
    fig.update_layout(
        title="Из чего складывается итоговый score",
        showlegend=False,
        height=420,
        margin=dict(l=20, r=20, t=60, b=20),
    )
    return fig


def build_structure_donut(
    dependence_now_value: float,
    historical_burden_value: float,
    future_burden_value: float,
):
    fig = go.Figure(
        data=[
            go.Pie(
                labels=[
                    "Текущая зависимость",
                    "Историческая экспозиция",
                    "Будущая экспозиция (12 мес)",
                ],
                values=[
                    dependence_now_value,
                    historical_burden_value,
                    future_burden_value,
                ],
                hole=0.58,
                textinfo="label+percent",
            )
        ]
    )
    fig.update_layout(
        title="Структура текущего результата",
        height=420,
        margin=dict(l=20, r=20, t=60, b=20),
    )
    return fig


def build_hsi_heatmap(current_cpd: float, current_ttfc: int):
    cpd_labels = ["≤ 10", "11–20", "21–30", "≥ 31"]
    ttfc_labels = ["> 60 мин", "31–60 мин", "6–30 мин", "≤ 5 мин"]

    z = [
        [0, 1, 2, 3],
        [1, 2, 3, 4],
        [2, 3, 4, 5],
        [3, 4, 5, 6],
    ]

    current_cpd_points = get_cpd_points(current_cpd)
    current_ttfc_points = get_ttfc_points(current_ttfc)

    x_map = {0: "≤ 10", 1: "11–20", 2: "21–30", 3: "≥ 31"}
    y_map = {0: "> 60 мин", 1: "31–60 мин", 2: "6–30 мин", 3: "≤ 5 мин"}

    fig = go.Figure(
        data=go.Heatmap(
            z=z,
            x=cpd_labels,
            y=ttfc_labels,
            text=z,
            texttemplate="%{text}",
            colorscale="RdYlGn_r",
            hovertemplate=(
                "Сигарет в день: %{x}<br>"
                "Первая сигарета: %{y}<br>"
                "HSI: %{z}<extra></extra>"
            ),
            colorbar_title="HSI",
        )
    )

    fig.add_trace(
        go.Scatter(
            x=[x_map[current_cpd_points]],
            y=[y_map[current_ttfc_points]],
            mode="markers+text",
            marker=dict(size=18, color="black", symbol="x"),
            text=["Текущее положение"],
            textposition="top center",
            name="Текущее положение",
        )
    )

    fig.update_layout(
        title="Текущий HSI-порог",
        xaxis_title="Сигарет в день",
        yaxis_title="Время до первой сигареты",
        height=420,
        margin=dict(l=20, r=20, t=60, b=20),
    )
    return fig


def build_component_comparison_chart(scenarios_df: pd.DataFrame):
    component_df = scenarios_df[
        [
            "Сценарий",
            "Текущая зависимость",
            "Исторический след",
            "Будущий риск на 12 мес",
        ]
    ].copy()

    long_df = component_df.melt(
        id_vars="Сценарий",
        var_name="Компонент",
        value_name="Баллы",
    )

    fig = px.bar(
        long_df,
        x="Баллы",
        y="Сценарий",
        color="Компонент",
        orientation="h",
        title="Как меняется структура score при разных сценариях",
    )
    fig.update_layout(
        xaxis_title="Баллы",
        yaxis_title="Сценарий",
        height=460,
        margin=dict(l=20, r=20, t=60, b=20),
        barmode="stack",
    )
    return fig


def build_monthly_trajectory_chart(scenarios_df: pd.DataFrame, historical_pack_years_value: float):
    grouped = (
        scenarios_df.groupby("Сигарет в день")["Сценарий"]
        .apply(list)
        .reset_index()
        .sort_values("Сигарет в день", ascending=False)
    )

    rows = []
    for _, group_row in grouped.iterrows():
        cpd_value = float(group_row["Сигарет в день"])
        scenario_titles = group_row["Сценарий"]
        titles_text = "; ".join(scenario_titles)

        projection = build_monthly_projection(
            historical_pack_years=historical_pack_years_value,
            cigarettes_per_day=cpd_value,
            months=12,
        )

        for item in projection:
            rows.append(
                {
                    "Траектория": f"{cpd_value:g} сиг/день",
                    "Описание": titles_text,
                    "Месяц": item["Месяц"],
                    "Pack-years": item["Pack-years"],
                }
            )

    proj_df = pd.DataFrame(rows)

    fig = px.line(
        proj_df,
        x="Месяц",
        y="Pack-years",
        color="Траектория",
        markers=True,
        hover_data={"Описание": True},
        title="Как будут расходиться сценарии по накопленной экспозиции за 12 месяцев",
    )
    fig.update_layout(
        xaxis_title="Месяц",
        yaxis_title="Pack-years",
        legend_title="Траектория",
        height=470,
        margin=dict(l=20, r=20, t=60, b=20),
    )
    return fig


def build_benefit_chart(scenarios_df: pd.DataFrame):
    graph_df = scenarios_df[scenarios_df["Сценарий"] != "Текущее состояние"].copy()
    fig = px.bar(
        graph_df.sort_values("Избежанная экспозиция за 12 мес"),
        x="Избежанная экспозиция за 12 мес",
        y="Сценарий",
        orientation="h",
        text="Избежанная экспозиция за 12 мес",
        title="Сколько pack-years удастся не накопить за 12 месяцев",
    )
    fig.update_traces(texttemplate="%{text:.2f}", textposition="outside")
    fig.update_layout(
        xaxis_title="Избежанная экспозиция, pack-years",
        yaxis_title="Сценарий",
        height=430,
        margin=dict(l=20, r=20, t=60, b=20),
    )
    return fig


def build_cigarettes_saved_chart(scenarios_df: pd.DataFrame):
    graph_df = scenarios_df[scenarios_df["Сценарий"] != "Текущее состояние"].copy()
    fig = px.bar(
        graph_df.sort_values("Сигарет не будет выкурено за 365 дней"),
        x="Сигарет не будет выкурено за 365 дней",
        y="Сценарий",
        orientation="h",
        text="Сигарет не будет выкурено за 365 дней",
        title="Сколько сигарет не будет выкурено за 365 дней",
    )
    fig.update_traces(texttemplate="%{text:.0f}", textposition="outside")
    fig.update_layout(
        xaxis_title="Сигарет за 365 дней",
        yaxis_title="Сценарий",
        height=430,
        margin=dict(l=20, r=20, t=60, b=20),
    )
    return fig


def build_score_reduction_chart(scenarios_df: pd.DataFrame):
    graph_df = scenarios_df[scenarios_df["Сценарий"] != "Текущее состояние"].copy()
    fig = px.bar(
        graph_df.sort_values("Снижение score сейчас"),
        x="Снижение score сейчас",
        y="Сценарий",
        orientation="h",
        text="Снижение score сейчас",
        title="Какой сценарий сильнее всего снижает текущий score",
    )
    fig.update_traces(texttemplate="%{text:.1f}", textposition="outside")
    fig.update_layout(
        xaxis_title="Снижение score",
        yaxis_title="Сценарий",
        height=430,
        margin=dict(l=20, r=20, t=60, b=20),
    )
    return fig


def build_current_score_chart(scenarios_df: pd.DataFrame):
    fig = px.bar(
        scenarios_df.sort_values("Score сейчас"),
        x="Score сейчас",
        y="Сценарий",
        orientation="h",
        text="Score сейчас",
        title="Как сценарии меняют текущий score прямо сейчас",
    )
    fig.update_traces(texttemplate="%{text:.1f}", textposition="outside")
    fig.update_layout(
        xaxis_title="Текущий score",
        yaxis_title="Сценарий",
        height=430,
        margin=dict(l=20, r=20, t=60, b=20),
    )
    return fig


# -------------------------------------------------
# Таблица сценариев
# -------------------------------------------------
scenarios_df = pd.DataFrame(scenarios)
current_row = scenarios_df.loc[scenarios_df["Сценарий"] == "Текущее состояние"].iloc[0]
current_score_now = float(current_row["Score сейчас"])

scenarios_df["Снижение score сейчас"] = current_score_now - scenarios_df["Score сейчас"]

display_df = scenarios_df.copy()
numeric_cols = [
    "Сигарет в день",
    "Текущая зависимость",
    "Исторический след",
    "Будущий риск на 12 мес",
    "Исторические pack-years",
    "Прирост pack-years за 12 мес",
    "Pack-years через 12 мес",
    "Сигарет не будет выкурено за 30 дней",
    "Сигарет не будет выкурено за 365 дней",
    "Избежанная экспозиция за 12 мес",
    "Score сейчас",
    "Снижение score сейчас",
]
for col in numeric_cols:
    display_df[col] = display_df[col].round(2)

# -------------------------------------------------
# Навигация сверху
# -------------------------------------------------
render_page_nav(
    prev_page="views/input_page.py",
    next_page="views/recommendations.py",
    prev_label="← К анкете",
    next_label="К рекомендациям →",
    nav_id="calc_top",
)

# -------------------------------------------------
# Верхние карточки
# -------------------------------------------------
label, level = score_status(current_score)

st.subheader("Итоговая аналитическая сводка")

top1, top2, top3, top4 = st.columns(4)
with top1:
    st.metric("Итоговый score", f"{current_score:.1f} / 100")
with top2:
    st.metric("HSI", f"{result['hsi']} / 6")
with top3:
    st.metric("Историческая экспозиция, pack-years", f"{historical_pack_years:.2f}")
with top4:
    st.metric("Прирост экспозиции за 12 мес, pack-years", f"{annual_pack_year_gain:.2f}")

info_box(
    f"Текущая категория: **{label}**. "
    f"Score собирается из трёх частей: текущая зависимость, уже накопленная табачная экспозиция и ожидаемый прирост экспозиции за ближайшие 12 месяцев.",
    level,
)

# -------------------------------------------------
# Практический смысл результата
# -------------------------------------------------
st.subheader("Практический смысл результата")

pr1, pr2, pr3 = st.columns(3)

with pr1:
    st.metric("Текущая зависимость", f"{dependence_now:.1f} / 50")
    st.caption("Поведенческий компонент “здесь и сейчас”, основанный на HSI.")

with pr2:
    st.metric("Исторический след курения", f"{historical_burden:.1f} / 20")
    st.caption("Уже накопленная табачная экспозиция, которая не исчезает мгновенно.")

with pr3:
    st.metric("Будущий риск на 12 мес", f"{future_burden_12m:.1f} / 30")
    st.caption("То, что ещё можно предотвратить, если изменить поведение сейчас.")

# -------------------------------------------------
# 1. Как формируется текущий результат
# -------------------------------------------------
st.subheader("1. Как формируется текущий результат")

viz1, viz2 = st.columns(2)
with viz1:
    st.plotly_chart(
        build_waterfall_chart(
            dependence_now,
            historical_burden,
            future_burden_12m,
            current_score,
        ),
        use_container_width=True,
    )
with viz2:
    st.plotly_chart(
        build_structure_donut(
            dependence_now,
            historical_burden,
            future_burden_12m,
        ),
        use_container_width=True,
    )

# -------------------------------------------------
# 2. Где пользователь находится на карте HSI
# -------------------------------------------------
st.subheader("2. Где пользователь находится на карте HSI")

st.plotly_chart(
    build_hsi_heatmap(cigarettes_per_day, first_cigarette_minutes),
    use_container_width=True,
)

next_cpd_target, next_cpd_title = get_next_cpd_target(cigarettes_per_day)
next_ttfc_target, next_ttfc_title = get_next_ttfc_target(first_cigarette_minutes)

threshold_text = []
if next_cpd_target is not None and next_cpd_title is not None:
    threshold_text.append(f"по сигаретам следующий практический шаг — **{next_cpd_title}**")
if next_ttfc_target is not None and next_ttfc_title is not None:
    threshold_text.append(f"по времени до первой сигареты следующий шаг — **{next_ttfc_title}**")

if threshold_text:
    st.info("Ближайшие практически значимые пороги HSI: " + "; ".join(threshold_text) + ".")
else:
    st.info("По HSI основные пороги уже минимальны; дальше сильнее влияет предотвращение будущей экспозиции.")

# -------------------------------------------------
# 3. Расшифровка расчёта
# -------------------------------------------------
st.subheader("3. Расшифровка расчёта")

explanation_df = pd.DataFrame(
    {
        "Показатель": [
            "Сигарет в день",
            "Минут до первой сигареты",
            "Баллы TTFC",
            "Баллы CPD",
            "HSI",
            "Текущая зависимость",
            "Исторические pack-years",
            "Исторический след",
            "Прирост pack-years за 12 мес",
            "Будущий риск на 12 мес",
            "Итоговый score",
        ],
        "Значение": [
            round(cigarettes_per_day, 1),
            first_cigarette_minutes,
            result["details"]["ttfc_points"],
            result["details"]["cpd_points"],
            result["hsi"],
            dependence_now,
            historical_pack_years,
            historical_burden,
            annual_pack_year_gain,
            future_burden_12m,
            current_score,
        ],
        "Что это означает": [
            "Текущее количество сигарет в сутки",
            "Через сколько минут после пробуждения появляется первая сигарета",
            "Часть HSI, зависящая от времени до первой сигареты",
            "Часть HSI, зависящая от числа сигарет в день",
            "Краткий индекс выраженности зависимости",
            "Поведенческая никотиновая нагрузка “здесь и сейчас”",
            "Уже накопленная табачная экспозиция за прошлые годы",
            "Вклад уже накопленного следа курения в текущий результат",
            "Сколько новой экспозиции добавится за год при текущем поведении",
            "Предотвратимая часть риска на горизонте 12 месяцев",
            "Итоговая интегральная оценка приложения",
        ],
    }
)
st.dataframe(explanation_df, hide_index=True, use_container_width=True)

# -------------------------------------------------
# 4. Сценарии изменений и их практическая выгода
# -------------------------------------------------
st.subheader("4. Персонализированные сценарии и их практическая выгода")

st.info(
    "Сценарии подбираются индивидуально под текущие данные пользователя. "
    "Они строятся не по жёсткому шаблону, а по ближайшим порогам HSI, мягкому персональному снижению и комбинированному шагу."
)

st.dataframe(
    display_df[
        [
            "Сценарий",
            "Обоснование",
            "Сигарет в день",
            "Минут до первой сигареты",
            "HSI",
            "Текущая зависимость",
            "Исторический след",
            "Будущий риск на 12 мес",
            "Исторические pack-years",
            "Прирост pack-years за 12 мес",
            "Pack-years через 12 мес",
            "Сигарет не будет выкурено за 30 дней",
            "Сигарет не будет выкурено за 365 дней",
            "Избежанная экспозиция за 12 мес",
            "Score сейчас",
            "Снижение score сейчас",
            "Категория",
        ]
    ],
    hide_index=True,
    use_container_width=True,
)

non_current = scenarios_df[scenarios_df["Сценарий"] != "Текущее состояние"].copy()
best_partial = non_current.sort_values(
    ["Снижение score сейчас", "Избежанная экспозиция за 12 мес"],
    ascending=[False, False],
).iloc[0]

st.success(
    f"Наиболее выгодный следующий шаг: **{best_partial['Сценарий']}**. "
    f"Он снижает текущий score на **{best_partial['Снижение score сейчас']:.1f}**, "
    f"позволяет не накопить **{best_partial['Избежанная экспозиция за 12 мес']:.2f} pack-years** за 12 месяцев "
    f"и избежать **{best_partial['Сигарет не будет выкурено за 365 дней']:.0f} сигарет** за год "
    f"по сравнению с текущим поведением."
)

st.markdown("### Короткое сравнение сценариев")
scenario_cols = st.columns(len(scenarios_df))
for i, row in scenarios_df.iterrows():
    with scenario_cols[i]:
        delta_text = None if row["Сценарий"] == "Текущее состояние" else f"-{row['Снижение score сейчас']:.1f}"
        st.metric(
            str(row["Сценарий"]),
            f"{row['Score сейчас']:.1f}",
            delta=delta_text,
        )
        st.caption(
            f"HSI: {int(row['HSI'])} | не будет выкурено за год: {row['Сигарет не будет выкурено за 365 дней']:.0f}"
        )

# -------------------------------------------------
# 5. Полезная визуализация сценариев
# -------------------------------------------------
st.subheader("5. Полезная визуализация сценариев")

g1, g2 = st.columns(2)
with g1:
    st.plotly_chart(build_score_reduction_chart(scenarios_df), use_container_width=True)
with g2:
    st.plotly_chart(build_benefit_chart(scenarios_df), use_container_width=True)

g3, g4 = st.columns(2)
with g3:
    st.plotly_chart(build_cigarettes_saved_chart(scenarios_df), use_container_width=True)
with g4:
    annual_gain_fig = px.bar(
        scenarios_df[scenarios_df["Сценарий"] != "Текущее состояние"].sort_values("Прирост pack-years за 12 мес"),
        x="Прирост pack-years за 12 мес",
        y="Сценарий",
        orientation="h",
        text="Прирост pack-years за 12 мес",
        title="Какой останется годовой прирост экспозиции при каждом сценарии",
    )
    annual_gain_fig.update_traces(texttemplate="%{text:.2f}", textposition="outside")
    annual_gain_fig.update_layout(
        xaxis_title="Pack-years за 12 мес",
        yaxis_title="Сценарий",
        height=430,
        margin=dict(l=20, r=20, t=60, b=20),
    )
    st.plotly_chart(annual_gain_fig, use_container_width=True)

g5, g6 = st.columns(2)
with g5:
    st.plotly_chart(build_current_score_chart(scenarios_df), use_container_width=True)
with g6:
    st.plotly_chart(build_component_comparison_chart(scenarios_df), use_container_width=True)

st.info(
    "На графике накопленной экспозиции часть линий может совпадать. "
    "Это нормально: если в двух сценариях одинаковое количество сигарет в день, "
    "то и прирост pack-years за 12 месяцев будет одинаковым. "
    "Изменение времени до первой сигареты влияет прежде всего на HSI и текущий score, а не на сам наклон траектории pack-years."
)

st.plotly_chart(
    build_monthly_trajectory_chart(scenarios_df, historical_pack_years),
    use_container_width=True,
)

# -------------------------------------------------
# Простое объяснение формул
# -------------------------------------------------
with st.expander("Как считается score — простое объяснение"):
    st.markdown("### Что именно оценивает приложение")

    st.write("Приложение разделяет никотиновую нагрузку на три части:")
    st.write("• **текущая зависимость** — насколько выражено курительное поведение прямо сейчас;")
    st.write("• **историческая экспозиция** — сколько табачной нагрузки уже накопилось за прошлые годы;")
    st.write("• **будущая экспозиция за 12 месяцев** — сколько новой нагрузки добавится, если ничего не менять.")

    st.markdown("### 1. Текущая зависимость: HSI")
    st.write(
        "HSI — это короткая шкала никотиновой зависимости. "
        "Она учитывает только два вопроса:"
    )
    st.write("• сколько сигарет человек курит в день;")
    st.write("• через сколько минут после пробуждения он выкуривает первую сигарету.")

    st.write("Баллы HSI за время до первой сигареты:")
    st.table(
        {
            "Время до первой сигареты": ["≤ 5 мин", "6–30 мин", "31–60 мин", "> 60 мин"],
            "Баллы": [3, 2, 1, 0],
        }
    )

    st.write("Баллы HSI за сигареты в день:")
    st.table(
        {
            "Сигарет в день": ["≤ 10", "11–20", "21–30", "≥ 31"],
            "Баллы": [0, 1, 2, 3],
        }
    )

    st.latex(r"HSI = P_{TTFC} + P_{CPD}")

    st.write(
        "В приложении HSI переводится в компонент **«Текущая зависимость»** по шкале от 0 до 50."
    )
    st.latex(r"Текущая\ зависимость = \frac{HSI}{6} \times 50")

    st.markdown("### 2. Историческая табачная экспозиция")
    st.write(
        "Для уже накопленного следа курения используется показатель **pack-years**. "
        "Он показывает, сколько табачной нагрузки человек накопил за всё время курения."
    )

    st.latex(r"PackYears = \frac{CPD}{20} \times Years")

    st.write("Где:")
    st.write("• **CPD** — сигарет в день;")
    st.write("• **20** — условное число сигарет в одной пачке;")
    st.write("• **Years** — стаж курения в годах.")

    st.write("Примеры:")
    st.write("• 20 сигарет в день × 1 год = 1 pack-year")
    st.write("• 10 сигарет в день × 2 года = 1 pack-year")
    st.write("• 5 сигарет в день × 4 года = 1 pack-year")

    st.write(
        "В приложении этот показатель переводится в компонент "
        "**«Исторический след курения»** по шкале от 0 до 20."
    )
    st.latex(r"Исторический\ след = \frac{\min(PackYears, 20)}{20} \times 20")

    st.markdown("### 3. Будущая экспозиция за 12 месяцев")
    st.write(
        "Чтобы показать, какой вред ещё можно предотвратить, приложение отдельно считает, "
        "сколько pack-years добавится за следующий год, если поведение не менять."
    )

    st.latex(r"Прирост\ pack\text{-}years\ за\ 12\ мес = \frac{CPD}{20}")

    st.write(
        "Этот показатель переводится в компонент "
        "**«Будущий риск на 12 месяцев»** по шкале от 0 до 30."
    )
    st.latex(r"Будущий\ риск\ на\ 12\ мес = \frac{\min(AnnualPYGain, 2)}{2} \times 30")

    st.markdown("### 4. Итоговый score")
    st.latex(
        r"Итоговый\ score = Текущая\ зависимость + Исторический\ след + Будущий\ риск\ на\ 12\ мес"
    )

    st.write(
        "Таким образом, итоговый score — это не только оценка зависимости, "
        "а интегральный показатель, который объединяет текущее поведение, "
        "уже накопленный след курения и предотвратимую будущую нагрузку."
    )

    st.markdown("### Источники и ссылки")
    st.write('• PhenX Toolkit о HSI: "two-item self-report measure"')
    st.code("https://www.phenxtoolkit.org/protocols/view/330201")

    st.write("• Heatherton et al., 1989 — классическая работа по HSI")
    st.code("https://pubmed.ncbi.nlm.nih.gov/2758152/")

    st.write('• National Cancer Institute о pack-year: "A way to measure the amount a person has smoked over a long period of time."')
    st.code("https://www.cancer.gov/publications/dictionaries/cancer-terms/def/pack-year")

    st.caption(
        "Научная основа модели — HSI и pack-years. "
        "Перевод этих показателей в итоговую шкалу приложения 0–100 — инженерная модель учебного MVP."
    )

st.divider()
render_page_nav(
    prev_page="views/input_page.py",
    next_page="views/recommendations.py",
    prev_label="← К анкете",
    next_label="К рекомендациям →",
    nav_id="calc_bottom",
)