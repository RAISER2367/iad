from scipy import stats


def two_way_anova(matrix: list[list[float]], alpha: float = 0.05) -> None:
    p = len(matrix)       # кількість рівнів фактора A (рядки)
    m = len(matrix[0])    # кількість рівнів фактора B (стовпці)
    n = p * m

    # 1. Загальне середнє (4.1)
    grand_mean = sum(sum(row) for row in matrix) / n

    # Середні по рядках (x_i*) та по стовпцях (x_*j)
    row_means = [sum(row) / m for row in matrix]
    col_means = [sum(matrix[i][j] for i in range(p)) / p for j in range(m)]

    # 2-3. Загальна сума квадратів S_x (4.2) та вибіркова дисперсія sigma_x^2 (4.3)
    s_x = sum((matrix[i][j] - grand_mean) ** 2 for i in range(p) for j in range(m))
    sigma_x_sq = s_x / n

    # 4-5. Фактор A: S_A (4.4) та sigma_A^2 (4.5)
    s_a = m * sum((rm - grand_mean) ** 2 for rm in row_means)
    sigma_a_sq = s_a / n

    # 6-7. Фактор B: S_B (4.6) та sigma_B^2 (4.7)
    s_b = p * sum((cm - grand_mean) ** 2 for cm in col_means)
    sigma_b_sq = s_b / n

    # 8-9. Остаточна сума квадратів S_0 (4.8) та дисперсія неврахованих факторів sigma_0^2 (4.9)
    s_0 = sum(
        (matrix[i][j] - row_means[i] - col_means[j] + grand_mean) ** 2
        for i in range(p)
        for j in range(m)
    )
    sigma_0_sq = s_0 / n

    # 10-12. Вибіркові дисперсії S_A^2 (4.10), S_B^2 (4.11) та остаточна S_0^2 (4.12)
    df_a = p - 1
    df_b = m - 1
    df_0 = (p - 1) * (m - 1)

    sa_sq = s_a / df_a
    sb_sq = s_b / df_b
    s0_sq = s_0 / df_0

    print("=== ПРОМІЖНІ РЕЗУЛЬТАТИ ===")
    print(f"Розмірність матриці: p = {p}, m = {m}, n = {n}")
    print(f"Загальне середнє (x_avg):     {grand_mean:.4f}")
    print(f"Середні по рядках (A):        {[round(r, 4) for r in row_means]}")
    print(f"Середні по стовпцях (B):      {[round(c, 4) for c in col_means]}\n")

    print(f"S_x = {s_x:.4f} | sigma_x^2 = {sigma_x_sq:.4f}")
    print(f"S_A = {s_a:.4f} | sigma_A^2 = {sigma_a_sq:.4f} | S_A^2 = {sa_sq:.4f} (k1 = {df_a})")
    print(f"S_B = {s_b:.4f} | sigma_B^2 = {sigma_b_sq:.4f} | S_B^2 = {sb_sq:.4f} (k1 = {df_b})")
    print(f"S_0 = {s_0:.4f} | sigma_0^2 = {sigma_0_sq:.4f} | S_0^2 = {s0_sq:.4f} (k2 = {df_0})\n")

    # 13-15. Перевірка значущості фактора A
    f_ac = sa_sq / s0_sq
    f_a_crit = stats.f.ppf(1 - alpha, dfn=df_a, dfd=df_0)

    print("=== ПЕРЕВІРКА ФАКТОРА A ===")
    print(f"F_A спостережуване:           {f_ac:.4f}")
    print(f"F_A критичне (k1={df_a}, k2={df_0}):   {f_a_crit:.4f}")
    if f_ac > f_a_crit:
        rho_a_sq = sigma_a_sq / sigma_x_sq
        print(f"Коефіцієнт детермінації rho_A^2: {rho_a_sq:.4f} ({rho_a_sq * 100:.2f}%)")
        print(
            f"Висновок: F_Ac > F_Aкр -> вплив фактора A є ЗНАЧУЩИМ "
            f"({rho_a_sq * 100:.2f}% загальної варіації).\n"
        )
    else:
        print("Висновок: F_Ac < F_Aкр -> вплив фактора A НЕ підтвердився.\n")

    # 16-18. Перевірка значущості фактора B
    f_bc = sb_sq / s0_sq
    f_b_crit = stats.f.ppf(1 - alpha, dfn=df_b, dfd=df_0)

    print("=== ПЕРЕВІРКА ФАКТОРА B ===")
    print(f"F_B спостережуване:           {f_bc:.4f}")
    print(f"F_B критичне (k1={df_b}, k2={df_0}):   {f_b_crit:.4f}")
    if f_bc > f_b_crit:
        rho_b_sq = sigma_b_sq / sigma_x_sq
        print(f"Коефіцієнт детермінації rho_B^2: {rho_b_sq:.4f} ({rho_b_sq * 100:.2f}%)")
        print(
            f"Висновок: F_Bc > F_Bкр -> вплив фактора B є ЗНАЧУЩИМ "
            f"({rho_b_sq * 100:.2f}% загальної варіації)."
        )
    else:
        print("Висновок: F_Bc < F_Bкр -> вплив фактора B НЕ підтвердився.")


if __name__ == "__main__":
    # Варіант 1 (рядки: A1..A4, стовпці: B1..B3)
    data_variant_1 = [
        [192, 185, 170],  # A1
        [188, 192, 202],  # A2
        [180, 193, 164],  # A3
        [200, 165, 174],  # A4
    ]

    two_way_anova(data_variant_1, alpha=0.05)