from __future__ import annotations

from typing import Dict, List, Optional

from calculations import (
    get_next_cpd_target,
    get_next_ttfc_target,
    get_personal_reduction_target,
)


def _find_scenario(scenarios: List[Dict], title: str) -> Optional[Dict]:
    for scenario in scenarios:
        if scenario["Сценарий"] == title:
            return scenario
    return None


def _build_best_partial_scenario(scenarios: List[Dict]) -> Optional[Dict]:
    current = _find_scenario(scenarios, "Текущее состояние")
    if not current:
        return None

    current_score = float(current["Score сейчас"])

    partials = []
    for scenario in scenarios:
        title = scenario["Сценарий"]
        if title in {"Текущее состояние", "Полный отказ сейчас"}:
            continue

        scenario_copy = dict(scenario)
        scenario_copy["Снижение score сейчас"] = round(
            current_score - float(scenario["Score сейчас"]),
            1,
        )
        partials.append(scenario_copy)

    if not partials:
        return None

    partials.sort(
        key=lambda s: (
            s["Снижение score сейчас"],
            float(s["Избежанная экспозиция за 12 мес"]),
            float(s["Сигарет не будет выкурено за 365 дней"]),
        ),
        reverse=True,
    )
    return partials[0]


def build_recommendation_plan(user_data: Dict, result: Dict, scenarios: List[Dict]) -> Dict:
    goal = user_data["goal"]
    cigarettes_per_day = float(user_data["cigarettes_per_day"])
    first_cigarette_minutes = int(user_data["first_cigarette_minutes"])
    craving_level = int(user_data["craving_level"])
    stress_level = int(user_data["stress_level"])
    sleep_hours = float(user_data["sleep_hours"])
    physical_activity = user_data["physical_activity"]
    nicotine_strength = int(user_data["nicotine_strength"])

    score = float(result["score"])
    hsi = int(result["hsi"])
    annual_gain = float(result["annual_pack_year_gain"])

    best_partial = _build_best_partial_scenario(scenarios)
    quit_scenario = _find_scenario(scenarios, "Полный отказ сейчас")

    next_ttfc_target, next_ttfc_title = get_next_ttfc_target(first_cigarette_minutes)
    next_cpd_target, next_cpd_title = get_next_cpd_target(cigarettes_per_day)
    personal_cpd_target, personal_cpd_title = get_personal_reduction_target(cigarettes_per_day)

    why_route: List[str] = []
    immediate_actions: List[str] = []
    support_actions: List[str] = []
    weekly_route: List[Dict[str, str]] = []
    medical_flag: Optional[str] = None

    if first_cigarette_minutes <= 30:
        why_route.append(
            "Первая сигарета появляется рано после пробуждения, а значит вклад текущей зависимости остаётся заметным."
        )
    if cigarettes_per_day > 10:
        why_route.append(
            "Количество сигарет уже влияет на повседневную никотиновую нагрузку и будущую экспозицию."
        )
    elif annual_gain >= 0.25:
        why_route.append(
            "Даже при умеренном числе сигарет за следующий год продолжает накапливаться новая табачная экспозиция."
        )
    if craving_level >= 7:
        why_route.append(
            "Высокая субъективная тяга повышает риск срывов, поэтому нужен поведенческий контроль триггеров."
        )
    if stress_level >= 7:
        why_route.append(
            "Высокий стресс повышает вероятность курения “по ситуации”, поэтому маршрут должен включать замену стрессовых ритуалов."
        )
    if sleep_hours < 6.5:
        why_route.append(
            "Недостаток сна может усиливать импульсивность и тягу, поэтому коррекция режима сна тоже полезна."
        )
    if physical_activity == "Низкая":
        why_route.append(
            "Низкая физическая активность уменьшает число естественных поведенческих альтернатив курению."
        )

    if goal == "Бросить курить":
        if score >= 45 or hsi >= 4:
            route_title = "Маршрут полного отказа с подготовительным этапом"
            route_subtitle = "Сначала стабилизируем поведение, затем выходим на дату полного отказа."
        else:
            route_title = "Маршрут раннего полного отказа"
            route_subtitle = "Можно двигаться к короткой подготовке и быстрой дате отказа."
    elif goal == "Снизить потребление":
        if cigarettes_per_day > 10 or annual_gain >= 0.5:
            route_title = "Маршрут контролируемого снижения"
            route_subtitle = "Главная цель — уменьшить повседневную нагрузку и годовой прирост экспозиции."
        else:
            route_title = "Маршрут микрошагов и закрепления"
            route_subtitle = "Главная цель — не допустить возврата к росту сигарет и постепенно уменьшать будущий риск."
    else:
        route_title = "Маршрут мониторинга и профилактики роста нагрузки"
        route_subtitle = "Главная цель — понять, что сильнее всего влияет на score, и не допустить ухудшения."

    if best_partial:
        immediate_actions.append(
            f"Главный ближайший шаг: **{best_partial['Сценарий']}**. "
            f"Он снижает текущий score на **{best_partial['Снижение score сейчас']:.1f}**, "
            f"помогает не накопить **{best_partial['Избежанная экспозиция за 12 мес']:.2f} pack-years** за 12 месяцев "
            f"и избежать **{best_partial['Сигарет не будет выкурено за 365 дней']:.0f} сигарет** за год."
        )

    if next_ttfc_target is not None and next_ttfc_title is not None:
        delta_minutes = next_ttfc_target - first_cigarette_minutes
        immediate_actions.append(
            f"Поведенческий шаг по времени до первой сигареты: **{next_ttfc_title}**, "
            f"то есть отложить первую сигарету минимум ещё на **{delta_minutes} мин**."
        )

    chosen_cpd_target = personal_cpd_target if personal_cpd_target is not None else next_cpd_target
    chosen_cpd_title = personal_cpd_title if personal_cpd_title is not None else next_cpd_title
    if chosen_cpd_target is not None and chosen_cpd_title is not None:
        delta_cigarettes = round(cigarettes_per_day - chosen_cpd_target, 1)
        immediate_actions.append(
            f"Шаг по количеству сигарет: **{chosen_cpd_title}**, "
            f"то есть уменьшить текущее количество примерно на **{delta_cigarettes:g} сиг/день**."
        )

    if craving_level >= 7:
        support_actions.append(
            "Вести короткий дневник тяги: время, ситуация, сила тяги по шкале 0–10, что помогло не закурить."
        )
    elif craving_level >= 4:
        support_actions.append(
            "Отмечать хотя бы 3 главных триггера в течение дня и заранее готовить заменяющее действие."
        )

    if stress_level >= 7:
        support_actions.append(
            "При стрессовом желании курить сначала делать короткий ритуал замены: 10 медленных вдохов, вода, 5 минут ходьбы."
        )
    elif stress_level >= 4:
        support_actions.append(
            "Связать часть сигарет со стрессовыми триггерами и выбрать для них альтернативу заранее."
        )

    if sleep_hours < 6.5:
        support_actions.append(
            "Стабилизировать сон: стараться держать фиксированное время отхода ко сну и сокращать вечерние стимулы."
        )

    if physical_activity == "Низкая":
        support_actions.append(
            "Добавить ежедневную прогулку 15–20 минут как заменяющий ритуал в типичное время курения."
        )
    elif physical_activity == "Средняя":
        support_actions.append(
            "Использовать короткую физическую паузу как альтернативу хотя бы для одной сигареты в день."
        )

    if nicotine_strength >= 7:
        support_actions.append(
            "Субъективно крепкие сигареты часто закрепляют ощущение “нужной” сильной дозы, поэтому стоит избегать усиления привычного ритуала."
        )

    if score >= 60 or hsi >= 5:
        medical_flag = (
            "Текущая нагрузка и выраженность зависимости уже высокие. "
            "Для реального отказа или выраженного снижения нагрузки лучше добавить очную медицинскую консультацию."
        )

    # Поэтапный маршрут
    if goal == "Бросить курить":
        weekly_route = [
            {
                "Этап": "Дни 1–3",
                "Задача": "Зафиксировать базовый ритм курения и главные триггеры.",
                "Практический смысл": "Понять, какие сигареты действительно “обязательные”, а какие привычные и заменяемые.",
            },
            {
                "Этап": "Дни 4–7",
                "Задача": "Сдвинуть первую сигарету позже и начать ограничивать число сигарет по выбранному сценарию.",
                "Практический смысл": "Снижать поведенческую зависимость без резкого провала контроля.",
            },
            {
                "Этап": "Неделя 2",
                "Задача": "Назначить дату полного отказа или очень жёсткого ограничения.",
                "Практический смысл": "Перевести процесс из режима “когда-нибудь” в конкретный план.",
            },
            {
                "Этап": "Неделя 3–4",
                "Задача": "Удерживать отказ или минимальный уровень курения, особенно в стрессовых ситуациях.",
                "Практический смысл": "Закрепить новый ритм и не дать триггерам вернуть старое поведение.",
            },
        ]
    elif goal == "Снизить потребление":
        weekly_route = [
            {
                "Этап": "Дни 1–3",
                "Задача": "Определить текущий предел сигарет в день и не превышать его.",
                "Практический смысл": "Сначала остановить автоматический рост и сделать поведение управляемым.",
            },
            {
                "Этап": "Дни 4–7",
                "Задача": "Перейти на персональный шаг снижения по количеству сигарет.",
                "Практический смысл": "Сразу уменьшить будущую экспозицию и число сигарет за месяц.",
            },
            {
                "Этап": "Неделя 2",
                "Задача": "Сдвинуть первую сигарету позже и сократить “необязательные” сигареты.",
                "Практический смысл": "Снизить именно поведенческий компонент зависимости.",
            },
            {
                "Этап": "Неделя 3–4",
                "Задача": "Закрепить новый уровень и решить, возможен ли следующий шаг вниз.",
                "Практический смысл": "Сделать снижение устойчивым, а не кратковременным.",
            },
        ]
    else:
        weekly_route = [
            {
                "Этап": "Дни 1–3",
                "Задача": "Наблюдать, какие параметры сильнее всего тянут score вверх.",
                "Практический смысл": "Понять, что менять выгоднее всего именно для этого пользователя.",
            },
            {
                "Этап": "Дни 4–7",
                "Задача": "Попробовать ближайший персональный шаг без жёсткого давления.",
                "Практический смысл": "Получить первый измеримый эффект без перегруза.",
            },
            {
                "Этап": "Неделя 2",
                "Задача": "Оценить, удалось ли уменьшить будущий прирост экспозиции.",
                "Практический смысл": "Сфокусироваться не только на зависимости, но и на предотвращаемом вреде.",
            },
            {
                "Этап": "Неделя 3–4",
                "Задача": "Решить, нужен ли более сильный сценарий или достаточно удержания.",
                "Практический смысл": "Избежать отката и стабилизировать поведение.",
            },
        ]

    summary = (
        f"Для этого пользователя сейчас самый практичный вектор — **{route_title.lower()}**. "
        f"Главная цель: уменьшить не только текущий score, но и будущий прирост табачной экспозиции."
    )

    return {
        "route_title": route_title,
        "route_subtitle": route_subtitle,
        "summary": summary,
        "why_route": why_route,
        "immediate_actions": immediate_actions,
        "support_actions": support_actions,
        "weekly_route": weekly_route,
        "best_partial": best_partial,
        "quit_scenario": quit_scenario,
        "medical_flag": medical_flag,
    }