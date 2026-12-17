import math
import matplotlib.pyplot as plt
from scipy import stats


def analyze_time_series(y: list[float], alpha_sig: float = 0.05, alpha_exp: float = 0.2) -> None:
    n = len(y)
    t = list(range(1, n + 1))

    # ==========================================================
    # 1. ОСНОВНІ ПОКАЗНИКИ РЯДУ ДИНАМІКИ
    # ==========================================================
    y_mean = sum(y) / n
    s = math.sqrt(sum((yi - y_mean) ** 2 for yi in y) / (n - 1))
    v = s / y_mean

    print("=== 1. ОСНОВНІ ПОКАЗНИКИ РЯДУ ===")
    print(f"Об'єм вибірки (n):                    {n}")
    print(f"Середній рівень (y_avg):              {y_mean:.4f}")
    print(f"Середньоквадратичне відхилення (s):   {s:.4f}")
    print(f"Коефіцієнт варіації (v):              {v:.4f} ({v * 100:.2f}%)\n")

    # ==========================================================
    # 2. АВТОКОРЕЛЯЦІЯ ТА КОРЕЛОГРАМА (L = 1..5)
    # ==========================================================
    print("=== 2. АВТОКОРЕЛЯЦІЯ (L = 1..5) ===")
    lags = [1, 2, 3, 4, 5]
    r_values = []
    r_crit_values = []

    print(f"{'Лаг L':<7} {'r(L)':<10} {'r* (крит.)':<12} {'Значущість'}")
    print("-" * 48)
    for L in lags:
        m = n - L
        yt = y[:m]
        yt_L = y[L:]

        mean_yt = sum(yt) / m
        mean_yt_L = sum(yt_L) / m
        mean_prod = sum(a * b for a, b in zip(yt, yt_L)) / m
        mean_yt_sq = sum(a ** 2 for a in yt) / m
        mean_yt_L_sq = sum(b ** 2 for b in yt_L) / m

        num = mean_prod - mean_yt * mean_yt_L
        den = math.sqrt((mean_yt_sq - mean_yt ** 2) * (mean_yt_L_sq - mean_yt_L ** 2))
        r_L = num / den
        r_values.append(r_L)

        # Критичне значення r* з Додатка (Табл. 2): r* = t* / sqrt(m - 2 + (t*)^2)
        t_crit_r = stats.t.ppf(1 - alpha_sig / 2, df=m - 2)
        r_crit = t_crit_r / math.sqrt(m - 2 + t_crit_r ** 2)
        r_crit_values.append(r_crit)

        status = "Істотна (|r| > r*)" if abs(r_L) > r_crit else "Незначна (|r| < r*)"
        print(f"{L:<7} {r_L:<10.4f} {r_crit:<12.4f} {status}")
    print()

    # ==========================================================
    # 3. ВИРІВНЮВАННЯ УСЕРЕДНЕННЯМ (m = 3 та m = 5)
    # ==========================================================
    # За 3 точками (формули 17-18)
    ma3 = [0.0] * n
    ma3[0] = (5 * y[0] + y[1] - y[2]) / 6
    for i in range(1, n - 1):
        ma3[i] = (y[i - 1] + y[i] + y[i + 1]) / 3
    ma3[-1] = (-y[-3] + 2 * y[-2] + 5 * y[-1]) / 6

    # За 5 точками (формули 19-20)
    ma5 = [0.0] * n
    ma5[0] = (3 * y[0] + 2 * y[1] + y[2] - y[3]) / 5
    ma5[1] = (4 * y[0] + 3 * y[1] + 2 * y[2] + y[3]) / 10
    for i in range(2, n - 2):
        ma5[i] = (y[i - 2] + y[i - 1] + y[i] + y[i + 1] + y[i + 2]) / 5
    ma5[-2] = (y[-4] + 2 * y[-3] + 3 * y[-2] + 4 * y[-1]) / 10
    ma5[-1] = (-y[-4] + y[-3] + 2 * y[-2] + 3 * y[-1]) / 5

    # ==========================================================
    # 4. ЕКСПОНЕНТНЕ ВИРІВНЮВАННЯ (alpha = 0.2)
    # ==========================================================
    exp_smooth = [y[0]]
    for i in range(1, n):
        exp_smooth.append(alpha_exp * y[i] + (1 - alpha_exp) * exp_smooth[i - 1])

    t_stud_n1 = stats.t.ppf(1 - alpha_sig / 2, df=n - 1)
    err_exp_smooth = t_stud_n1 * s * math.sqrt(alpha_exp / (2 - alpha_exp))
    err_exp_level = t_stud_n1 * s * math.sqrt(1 + alpha_exp / (2 - alpha_exp))

    print(f"=== 3-4. ЕКСПОНЕНТНЕ ВИРІВНЮВАННЯ (alpha = {alpha_exp}) ===")
    print(f"Останній згладжений рівень (y~_n):    {exp_smooth[-1]:.4f}")
    print(f"Прогноз згладженого рівня (y~_n+1):   {exp_smooth[-1]:.4f} ± {err_exp_smooth:.4f}")
    print(f"Вірогідний проміжок для y_n+1:        {exp_smooth[-1]:.4f} ± {err_exp_level:.4f}\n")

    # ==========================================================
    # 5. ЛІНІЙНИЙ ТРЕНД ЗА МНК, ANOVA ТА ПРОГНОЗ
    # ==========================================================
    t_mean = (n + 1) / 2
    t_sq_mean = (n + 1) * (2 * n + 1) / 6
    yt_mean = sum(ti * yi for ti, yi in zip(t, y)) / n

    b1 = (yt_mean - y_mean * t_mean) / (t_sq_mean - t_mean ** 2)
    b0 = y_mean - b1 * t_mean
    y_hat = [b0 + b1 * ti for ti in t]

    # Дисперсійний аналіз лінійного тренда (Табл. 1)
    ss_x = (b1 ** 2) * n * ((n ** 2 - 1) / 12)
    ss_e = sum((yi - yhi) ** 2 for yi, yhi in zip(y, y_hat))
    ss_t = sum((yi - y_mean) ** 2 for yi in y)

    ms_x = ss_x / 1
    ms_e = ss_e / (n - 2)  # залишкова дисперсія s_e^2
    s_e = math.sqrt(ms_e)

    f_e = ms_x / ms_e
    f_crit = stats.f.ppf(1 - alpha_sig, dfn=1, dfd=n - 2)

    # Оцінки дисперсій параметрів та їх вірогідні проміжки
    sum_t_diff_sq = sum((ti - t_mean) ** 2 for ti in t)
    s_b1_sq = ms_e / sum_t_diff_sq
    s_b0_sq = ms_e * (1 / n + (t_mean ** 2) / sum_t_diff_sq)

    t_stud_n2 = stats.t.ppf(1 - alpha_sig / 2, df=n - 2)
    db0 = t_stud_n2 * math.sqrt(s_b0_sq)
    db1 = t_stud_n2 * math.sqrt(s_b1_sq)

    print("=== 5. ЛІНІЙНИЙ ТРЕНД (МНК) ТА ДИСПЕРСІЙНИЙ АНАЛІЗ ===")
    print(f"Рівняння тренда:  y^(t) = {b0:.4f} + ({b1:.4f}) * t")
    print(f"SS_x = {ss_x:.4f} | SS_e = {ss_e:.4f} | SS_T = {ss_t:.4f}")
    print(f"MS_x = {ms_x:.4f} | MS_e (s_e^2) = {ms_e:.4f}")
    print(f"F_емп = {f_e:.4f} | F_кр (1, {n-2}) = {f_crit:.4f}")
    if f_e > f_crit:
        print("Висновок ANOVA: F_емп > F_кр -> лінійна тенденція є ІСТОТНОЮ.")
    else:
        print("Висновок ANOVA: F_емп <= F_кр -> лінійна тенденція НЕ істотна.")

    print(f"\nДисперсія b0: s_b0^2 = {s_b0_sq:.4f} | Вірогідний проміжок b0: [{b0 - db0:.4f}; {b0 + db0:.4f}]")
    print(f"Дисперсія b1: s_b1^2 = {s_b1_sq:.6f} | Вірогідний проміжок b1: [{b1 - db1:.4f}; {b1 + db1:.4f}]")

    print("\nПрогноз на моменти часу t = 34 та t = 42 (надійність 0.95):")
    for tp in [34, 42]:
        yp = b0 + b1 * tp
        delta_p = t_stud_n2 * s_e * math.sqrt(1 + 1 / n + ((tp - t_mean) ** 2) / sum_t_diff_sq)
        print(f"  t = {tp}: y^ = {yp:.4f} ± {delta_p:.4f}  ->  [{yp - delta_p:.4f}; {yp + delta_p:.4f}]")
    print()

    # ==========================================================
    # 6. КРИТЕРІЙ ДАРБІНА — ВАТСОНА (АВТОКОРЕЛЯЦІЯ ЗАЛИШКІВ)
    # ==========================================================
    residuals = [yi - yhi for yi, yhi in zip(y, y_hat)]
    dw_num = sum((residuals[i] - residuals[i - 1]) ** 2 for i in range(1, n))
    dw_den = sum(ei ** 2 for ei in residuals)
    dw = dw_num / dw_den

    # Критичні значення з Табл. 3 Додатка для n≈30, alpha=0.05, k=1
    d1, d2 = 1.36, 1.49

    print("=== 6. КРИТЕРІЙ ДАРБІНА — ВАТСОНА ===")
    print(f"Емпіричне значення DW (d): {dw:.4f} (d1 = {d1}, d2 = {d2})")
    if dw < d1:
        print("Висновок DW: d < d1 -> наявна ДОДАТНА автокореляція залишків.")
    elif dw > 4 - d1:
        print("Висновок DW: d > 4 - d1 -> наявна ВІД'ЄМНА автокореляція залишків.")
    elif d2 <= dw <= 4 - d2:
        print("Висновок DW: d2 <= d <= 4 - d2 -> автокореляція залишків ВІДСУТНЯ (модель адекватна).")
    else:
        print("Висновок DW: потрапляння в зону невизначеності, потрібні додаткові дослідження.")

    # ==========================================================
    # 7. ПОБУДОВА ГРАФІКІВ (КОРЕЛОГРАМА ТА ЗГЛАДЖУВАННЯ)
    # ==========================================================
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

    # Графік 1: Корелограма
    ax1.plot(lags, r_values, marker="o", linewidth=2, label="r(L)")
    ax1.plot(lags, r_crit_values, linestyle="--", color="red", label="+r* (крит.)")
    ax1.plot(lags, [-rc for rc in r_crit_values], linestyle="--", color="red", label="-r* (крит.)")
    ax1.axhline(0, color="black", linewidth=0.8)
    ax1.set_title("Корелограма часового ряду")
    ax1.set_xlabel("Лаг L")
    ax1.set_ylabel("Коефіцієнт автокореляції r(L)")
    ax1.set_xticks(lags)
    ax1.grid(True, linestyle="--", alpha=0.6)
    ax1.legend()

    # Графік 2: Часовий ряд, вирівнювання та тренд
    ax2.plot(t, y, marker="o", markersize=4, label="Вихідний ряд y(t)", color="gray", alpha=0.7)
    ax2.plot(t, ma3, label="Усереднення (m=3)", linewidth=1.8)
    ax2.plot(t, ma5, label="Усереднення (m=5)", linewidth=1.8)
    ax2.plot(t, exp_smooth, label=f"Експонентне (α={alpha_exp})", linestyle="-.", linewidth=1.8)
    ax2.plot(t, y_hat, label="Лінійний тренд (МНК)", color="red", linewidth=2)
    ax2.set_title("Аналіз та згладжування ряду динаміки")
    ax2.set_xlabel("Час t")
    ax2.set_ylabel("Амплітуда сигналу Y")
    ax2.grid(True, linestyle="--", alpha=0.6)
    ax2.legend()

    plt.tight_layout()
    plt.savefig("lab4_results.png", dpi=150)
    plt.show()


if __name__ == "__main__":
    # Варіант 1 (вихідний ряд без змін, n = 32)
    y_variant_1 = [
        9, 6, 3, 8, 15, 5, 7, 6, 13, 9, 4, 10, 15, 7, 6, 8,
        12, 2, 4, 5, 11, 7, 7, 8, 12, 4, 6, 3, 14, 10, 5, 7,
    ]

    analyze_time_series(y_variant_1, alpha_sig=0.05, alpha_exp=0.2)