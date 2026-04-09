from __future__ import annotations

from typing import Dict, List, Optional, Tuple


def clamp(value: float, min_value: float, max_value: float) -> float:
    return max(min_value, min(value, max_value))


def get_ttfc_points(minutes: int) -> int:
    """
    TTFC = time to first cigarette
    Баллы HSI:
    <= 5 мин -> 3
    6-30 мин -> 2
    31-60 мин -> 1
    > 60 мин -> 0
    """
    if minutes <= 5:
        return 3
    if minutes <= 30:
        return 2
    if minutes <= 60:
        return 1
    return 0


def get_cpd_points(cigarettes_per_day: float) -> int:
    """
    CPD = cigarettes per day
    Баллы HSI:
    <= 10 -> 0
    11-20 -> 1
    21-30 -> 2
    >= 31 -> 3
    """
    if cigarettes_per_day <= 10:
        return 0
    if cigarettes_per_day <= 20:
        return 1
    if cigarettes_per_day <= 30:
        return 2
    return 3


def get_hsi_category(hsi: int) -> str:
    if hsi <= 1:
        return "Низкая зависимость"
    if hsi <= 4:
        return "Средняя зависимость"
    return "Высокая зависимость"


def get_pack_years(cigarettes_per_day: float, smoking_years: float) -> float:
    """
    Pack-years = (сигареты в день / 20) * годы курения
    """
    return round((cigarettes_per_day / 20.0) * smoking_years, 2)


def get_annual_pack_year_gain(cigarettes_per_day: float) -> float:
    """
    Сколько pack-years добавится за 12 месяцев,
    если текущее поведение не менять.
    """
    return round(cigarettes_per_day / 20.0, 2)


def get_dependence_score(hsi: int) -> float:
    """
    Компонент "Текущая зависимость": 0..50
    """
    return round((hsi / 6.0) * 50.0, 1)


def get_historical_burden_score(historical_pack_years: float) -> float:
    """
    Компонент "Исторический след": 0..20
    Для MVP насыщаем шкалу на уровне 20 pack-years.
    """
    return round((min(historical_pack_years, 20.0) / 20.0) * 20.0, 1)


def get_future_burden_score(annual_pack_year_gain: float) -> float:
    """
    Компонент "Будущий риск на 12 мес": 0..30
    Для MVP насыщаем шкалу на уровне 2 pack-years/год.
    Это позволяет лучше различать людей с разным текущим CPD.
    """
    return round((min(annual_pack_year_gain, 2.0) / 2.0) * 30.0, 1)


def get_load_category(score: float) -> str:
    if score < 20:
        return "Низкая нагрузка"
    if score < 40:
        return "Умеренная нагрузка"
    if score < 60:
        return "Выраженная нагрузка"
    if score < 80:
        return "Высокая нагрузка"
    return "Очень высокая нагрузка"


def calculate_core_scores(
    cigarettes_per_day: float,
    first_cigarette_minutes: int,
    historical_pack_years: float,
) -> Dict:
    """
    Ядро прикладной модели:
    - Текущая зависимость: HSI -> 0..50
    - Исторический след: historical pack-years -> 0..20
    - Будущий риск на 12 мес: annual pack-year gain -> 0..30
    """
    if cigarettes_per_day <= 0:
        ttfc_points = 0
        cpd_points = 0
        hsi = 0
        hsi_category = "Нет текущего курения"
        dependence_now = 0.0
        annual_pack_year_gain = 0.0
    else:
        ttfc_points = get_ttfc_points(first_cigarette_minutes)
        cpd_points = get_cpd_points(cigarettes_per_day)
        hsi = ttfc_points + cpd_points
        hsi_category = get_hsi_category(hsi)
        dependence_now = get_dependence_score(hsi)
        annual_pack_year_gain = get_annual_pack_year_gain(cigarettes_per_day)

    historical_burden = get_historical_burden_score(historical_pack_years)
    future_burden_12m = get_future_burden_score(annual_pack_year_gain)

    total_score = round(
        clamp(dependence_now + historical_burden + future_burden_12m, 0.0, 100.0),
        1,
    )

    return {
        "ttfc_points": ttfc_points,
        "cpd_points": cpd_points,
        "hsi": hsi,
        "hsi_category": hsi_category,
        "dependence_now": dependence_now,
        "historical_burden": historical_burden,
        "future_burden_12m": future_burden_12m,
        "annual_pack_year_gain": annual_pack_year_gain,
        "score": total_score,
        "category": get_load_category(total_score),
    }


def calculate_nicotine_load(user_data: Dict) -> Dict:
    cigarettes_per_day = float(user_data["cigarettes_per_day"])
    smoking_years = float(user_data["smoking_years"])
    first_cigarette_minutes = int(user_data["first_cigarette_minutes"])

    historical_pack_years = get_pack_years(cigarettes_per_day, smoking_years)

    core = calculate_core_scores(
        cigarettes_per_day=cigarettes_per_day,
        first_cigarette_minutes=first_cigarette_minutes,
        historical_pack_years=historical_pack_years,
    )

    return {
        "score": core["score"],
        "category": core["category"],
        "hsi": core["hsi"],
        "hsi_category": core["hsi_category"],
        "pack_years": historical_pack_years,
        "dependence_now": core["dependence_now"],
        "historical_burden": core["historical_burden"],
        "future_burden_12m": core["future_burden_12m"],
        "annual_pack_year_gain": core["annual_pack_year_gain"],
        "details": {
            "ttfc_points": core["ttfc_points"],
            "cpd_points": core["cpd_points"],
            "cigarettes_per_day": cigarettes_per_day,
            "smoking_years": smoking_years,
            "first_cigarette_minutes": first_cigarette_minutes,
        },
    }


def get_next_cpd_target(cigarettes_per_day: float) -> Tuple[Optional[float], Optional[str]]:
    """
    Следующий HSI-значимый порог по количеству сигарет.
    """
    if cigarettes_per_day > 30:
        return 30.0, "Следующий порог по сигаретам: до 30 сиг/день"
    if cigarettes_per_day > 20:
        return 20.0, "Следующий порог по сигаретам: до 20 сиг/день"
    if cigarettes_per_day > 10:
        return 10.0, "Следующий порог по сигаретам: до 10 сиг/день"
    if cigarettes_per_day > 5:
        return 5.0, "Снижение до 5 сиг/день"
    if cigarettes_per_day > 2:
        return 2.0, "Снижение до 2 сиг/день"
    if cigarettes_per_day > 1:
        return 1.0, "Снижение до 1 сиг/день"
    return None, None


def get_personal_reduction_target(cigarettes_per_day: float) -> Tuple[Optional[float], Optional[str]]:
    """
    Персональный мягкий шаг по количеству сигарет.
    Нужен, чтобы сценарии были полезны и для людей,
    которые уже находятся ниже основных HSI-порогов.
    """
    if cigarettes_per_day > 25:
        target = round(cigarettes_per_day * 0.75, 1)
    elif cigarettes_per_day > 15:
        target = round(cigarettes_per_day * 0.70, 1)
    elif cigarettes_per_day > 7:
        target = round(cigarettes_per_day * 0.65, 1)
    elif cigarettes_per_day > 3:
        target = round(cigarettes_per_day * 0.60, 1)
    elif cigarettes_per_day > 1:
        target = round(cigarettes_per_day * 0.50, 1)
    else:
        return None, None

    if target >= cigarettes_per_day:
        return None, None

    target = max(target, 0.5)
    return target, f"Персональный шаг по количеству: до {target:g} сиг/день"


def get_next_ttfc_target(first_cigarette_minutes: int) -> Tuple[Optional[int], Optional[str]]:
    """
    Следующий HSI-значимый порог по времени до первой сигареты.
    """
    if first_cigarette_minutes <= 5:
        return 6, "Следующий порог по первой сигарете: 6–30 мин"
    if first_cigarette_minutes <= 30:
        return 31, "Следующий порог по первой сигарете: 31–60 мин"
    if first_cigarette_minutes <= 60:
        return 61, "Следующий порог по первой сигарете: > 60 мин"
    return None, None


def build_monthly_projection(
    historical_pack_years: float,
    cigarettes_per_day: float,
    months: int = 12,
) -> List[Dict]:
    annual_gain = cigarettes_per_day / 20.0
    monthly_gain = annual_gain / 12.0

    rows = []
    for month in range(months + 1):
        projected_pack_years = round(historical_pack_years + monthly_gain * month, 3)
        rows.append(
            {
                "Месяц": month,
                "Pack-years": projected_pack_years,
            }
        )
    return rows


def build_scenarios(user_data: Dict) -> List[Dict]:
    """
    Персонализированные сценарии строятся на основе конкретных данных пользователя:
    - текущее состояние
    - следующий значимый порог HSI по времени до первой сигареты
    - следующий значимый порог / персональный шаг по количеству сигарет
    - комбинированный персональный шаг
    - полный отказ
    """
    current_cigarettes = float(user_data["cigarettes_per_day"])
    smoking_years = float(user_data["smoking_years"])
    current_ttfc = int(user_data["first_cigarette_minutes"])

    historical_pack_years = get_pack_years(current_cigarettes, smoking_years)

    scenarios: List[Dict] = []
    used_titles = set()
    used_states = set()

    def add_scenario(
        title: str,
        scenario_cpd: float,
        scenario_ttfc: int,
        rationale: str,
    ) -> None:
        state_key = (round(float(scenario_cpd), 2), int(scenario_ttfc))
        if title in used_titles or state_key in used_states:
            return

        core = calculate_core_scores(
            cigarettes_per_day=scenario_cpd,
            first_cigarette_minutes=scenario_ttfc,
            historical_pack_years=historical_pack_years,
        )

        annual_pack_year_gain = core["annual_pack_year_gain"]
        projected_pack_years_12m = round(historical_pack_years + annual_pack_year_gain, 2)

        cigarettes_avoided_30d = max(round((current_cigarettes - scenario_cpd) * 30.0, 1), 0.0)
        cigarettes_avoided_365d = max(round((current_cigarettes - scenario_cpd) * 365.0, 1), 0.0)
        pack_years_avoided_12m = max(
            round(get_annual_pack_year_gain(current_cigarettes) - annual_pack_year_gain, 2),
            0.0,
        )

        scenarios.append(
            {
                "Сценарий": title,
                "Обоснование": rationale,
                "Сигарет в день": scenario_cpd,
                "Минут до первой сигареты": scenario_ttfc,
                "HSI": core["hsi"],
                "Текущая зависимость": core["dependence_now"],
                "Исторический след": core["historical_burden"],
                "Будущий риск на 12 мес": core["future_burden_12m"],
                "Исторические pack-years": historical_pack_years,
                "Прирост pack-years за 12 мес": annual_pack_year_gain,
                "Pack-years через 12 мес": projected_pack_years_12m,
                "Сигарет не будет выкурено за 30 дней": cigarettes_avoided_30d,
                "Сигарет не будет выкурено за 365 дней": cigarettes_avoided_365d,
                "Избежанная экспозиция за 12 мес": pack_years_avoided_12m,
                "Score сейчас": core["score"],
                "Категория": core["category"],
            }
        )

        used_titles.add(title)
        used_states.add(state_key)

    add_scenario(
        "Текущее состояние",
        current_cigarettes,
        current_ttfc,
        "Базовый сценарий для сравнения со всеми остальными.",
    )

    next_ttfc_target, next_ttfc_title = get_next_ttfc_target(current_ttfc)
    next_cpd_target, next_cpd_title = get_next_cpd_target(current_cigarettes)
    personal_cpd_target, personal_cpd_title = get_personal_reduction_target(current_cigarettes)

    if next_ttfc_target is not None and next_ttfc_title is not None:
        add_scenario(
            next_ttfc_title,
            current_cigarettes,
            next_ttfc_target,
            "Ближайший значимый шаг по HSI за счёт более поздней первой сигареты.",
        )

    if next_cpd_target is not None and next_cpd_title is not None:
        add_scenario(
            next_cpd_title,
            next_cpd_target,
            current_ttfc,
            "Ближайший значимый шаг по количеству сигарет.",
        )

    if personal_cpd_target is not None and personal_cpd_title is not None:
        add_scenario(
            personal_cpd_title,
            personal_cpd_target,
            current_ttfc,
            "Индивидуальный мягкий шаг по снижению количества сигарет.",
        )

    combined_cpd = personal_cpd_target
    if combined_cpd is None:
        combined_cpd = next_cpd_target

    combined_ttfc = next_ttfc_target

    if combined_cpd is not None or combined_ttfc is not None:
        final_cpd = combined_cpd if combined_cpd is not None else current_cigarettes
        final_ttfc = combined_ttfc if combined_ttfc is not None else current_ttfc

        if final_cpd != current_cigarettes or final_ttfc != current_ttfc:
            add_scenario(
                "Комбинированный персональный шаг",
                final_cpd,
                final_ttfc,
                "Одновременное улучшение по количеству сигарет и/или по времени до первой сигареты.",
            )

    add_scenario(
        "Полный отказ сейчас",
        0.0,
        current_ttfc,
        "Максимальное уменьшение текущей зависимости и полное предотвращение новой экспозиции.",
    )

    return scenarios