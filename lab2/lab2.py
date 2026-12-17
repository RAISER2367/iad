import math
from scipy import stats


def one_way_anova(groups: dict[str, list[float]], alpha: float = 0.05) -> None:
    v = len(groups)
    n_list = [len(vals) for vals in groups.values()]
    n = sum(n_list)
    names = list(groups.keys())
    values_list = list(groups.values())

    print("==========================================")
    print("ЕТАП 1. ПЕРЕВІРКА РІВНОСТІ ДИСПЕРСІЙ (КРИТЕРІЙ БАРТЛЕТТА)")
    print("==========================================")

    # 1. Групові середні
    means = [sum(vals) / len(vals) for vals in values_list]

    # 2. Вибіркові групові дисперсії (sigma_hat^2)
    sample_vars = [
        sum((y - m) ** 2 for y in vals) / len(vals)
        for vals, m in zip(values_list, means)
    ]

    # 3. Незміщені оцінки групових дисперсій (s_i^2)
    unbiased_vars = [
        sv * (ni / (ni - 1)) for sv, ni in zip(sample_vars, n_list)
    ]

    for name, ni, m, sv, uv in zip(names, n_list, means, sample_vars, unbiased_vars):
        print(f"{name:<12} | n={ni} | Y_avg={m:.4f} | sigma^2={sv:.4f} | s^2={uv:.4f}")

    # 4. Оцінка залишкової (об'єднаної) дисперсії s_0^2
    df_total_within = sum(ni - 1 for ni in n_list)
    s0_sq = sum((ni - 1) * uv for ni, uv in zip(n_list, unbiased_vars)) / df_total_within
    print(f"\nОцінка залишкової дисперсії (s0^2): {s0_sq:.4f}")

    # 5. Коефіцієнт q та спостережуване значення Хі-квадрат
    sum_inv = sum(1 / (ni - 1) for ni in n_list)
    q = 1 / (1 + (1 / (3 * (v - 1))) * (sum_inv - 1 / df_total_within))
    chi2_obs = q * sum(
        (ni - 1) * math.log(s0_sq / uv) for ni, uv in zip(n_list, unbiased_vars)
    )

    # 6. Перевірка умови n_i > 3
    condition_n = all(ni > 3 for ni in n_list)
    print(f"Умова n_i > 3 виконується:          {condition_n}")

    # 7-8. Критична точка Хі-квадрат та порівняння
    k_chi2 = v - 1
    chi2_crit = stats.chi2.ppf(1 - alpha, df=k_chi2)
    print(f"q:                                  {q:.6f}")
    print(f"Хі^2 спостережуване:                {chi2_obs:.4f}")
    print(f"Хі^2 критичне (alpha={alpha}, k={k_chi2}):   {chi2_crit:.4f}")

    if chi2_obs < chi2_crit:
        print("Висновок Етапу 1: Хі^2_спос < Хі^2_кр -> гіпотезу H0 про рівність дисперсій ПРИЙМАЄМО.\n")
    else:
        print("Висновок Етапу 1: Хі^2_спос >= Хі^2_кр -> дисперсії НЕ рівні (умова порушена).\n")

    print("==========================================")
    print("ЕТАП 2. ОДНОФАКТОРНИЙ ДИСПЕРСІЙНИЙ АНАЛІЗ")
    print("==========================================")

    # 9. Загальне середнє
    all_values = [y for vals in values_list for y in vals]
    grand_mean = sum(all_values) / n
    print(f"Загальне середнє (Y_avg):           {grand_mean:.4f}")

    # 10. Загальна сума квадратів відхилень (S_y)
    s_y = sum((y - grand_mean) ** 2 for y in all_values)

    # 11. Оцінка вибіркової дисперсії (sigma_y^2)
    sigma_y_sq = s_y / n

    # 12. Факторна варіація (S_f)
    s_f = sum(((m - grand_mean) ** 2) * ni for m, ni in zip(means, n_list))

    # 13. Оцінка дисперсії групових середніх (sigma_f^2)
    sigma_f_sq = s_f / n

    # 14. Оцінка середньої з групових дисперсій (sigma_z^2)
    sigma_z_sq = sigma_y_sq - sigma_f_sq

    # 15. Залишкова варіація (S_z)
    s_z = s_y - s_f

    # 16-17. Факторна та залишкова дисперсії
    k1 = v - 1
    k2 = n - v
    sf_sq = s_f / k1
    sz_sq = s_z / k2

    print(f"Загальна сума квадратів (S_y):      {s_y:.4f}")
    print(f"Факторна сума квадратів (S_Ф):      {s_f:.4f}")
    print(f"Залишкова сума квадратів (S_З):     {s_z:.4f}")
    print(f"Факторна дисперсія (s_Ф^2):         {sf_sq:.4f} (k1 = {k1})")
    print(f"Залишкова дисперсія (s_З^2):        {sz_sq:.4f} (k2 = {k2})")

    # 18-22. Критерій Фішера та коефіцієнт детермінації
    if sf_sq <= sz_sq:
        print("\nОскільки s_Ф^2 <= s_З^2, спостереження НЕ підтверджують вплив фактора на ознаку.")
        return

    f_obs = sf_sq / sz_sq
    f_crit = stats.f.ppf(1 - alpha, dfn=k1, dfd=k2)

    print(f"\nF спостережуване:                   {f_obs:.4f}")
    print(f"F критичне (alpha={alpha}, k1={k1}, k2={k2}): {f_crit:.4f}")

    if f_obs > f_crit:
        rho_sq = sigma_f_sq / sigma_y_sq
        print(f"Коефіцієнт детермінації (rho^2):    {rho_sq:.4f} ({rho_sq * 100:.2f}%)")
        print(
            f"\nВИСНОВОК: Оскільки F_спос > F_кр, нульову гіпотезу відхиляємо.\n"
            f"Вплив фактора (партії сировини) на розривне навантаження є СТАТИСТИЧНО ЗНАЧУЩИМ.\n"
            f"{rho_sq * 100:.2f}% варіації розривного навантаження пояснюється відмінностями між партіями."
        )
    else:
        print(
            "\nВИСНОВОК: Оскільки F_спос < F_кр, вплив фактора на ознаку НЕ підтвердився."
        )


if __name__ == "__main__":
    # Варіант 1 (Таблиця 1): розривне навантаження для 4 партій сировини
    data_variant_1 = {
        "Партія 1": [200, 140, 170, 145, 165],
        "Партія 2": [190, 150, 210, 150, 150],
        "Партія 3": [230, 190, 200, 190, 200],
        "Партія 4": [150, 170, 150, 170, 180],
    }

    one_way_anova(data_variant_1, alpha=0.05)