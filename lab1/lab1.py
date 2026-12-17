import math
import re
from collections import Counter
import requests
from bs4 import BeautifulSoup
import matplotlib.pyplot as plt


def parse_prices(pages: int = 6) -> list[tuple[str, float]]:
    """Парсинг назв і цін товарів (6 сторінок * 20 товарів = 120 значень > 100)."""
    items = []
    base_url = "https://books.toscrape.com/catalogue/page-{}.html"

    for page in range(1, pages + 1):
        url = base_url.format(page)
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")

        for product in soup.select("article.product_pod"):
            title = product.h3.a["title"].strip()
            price_text = product.select_one("p.price_color").text.strip()
            # Витягуємо числове значення ціни (ігноруємо символ валюти £)
            price = float(re.sub(r"[^\d.]", "", price_text))
            items.append((title, price))

    return items


def calculate_mode(data: list[float]) -> str:
    """Обчислення моди за правилами з методички."""
    counts = Counter(data)
    max_freq = max(counts.values())

    # Якщо всі значення зустрічаються однаково часто — моди немає
    if len(set(counts.values())) == 1:
        return "Моди немає (усі значення мають однакову частоту)"

    modes = sorted([val for val, freq in counts.items() if freq == max_freq])

    if len(modes) == 1:
        return f"{modes[0]:.2f} (частота: {max_freq})"

    # Перевірка, чи два значення є суміжними у відсортованому унікальному ряді
    unique_sorted = sorted(counts.keys())
    if len(modes) == 2:
        idx1, idx2 = unique_sorted.index(modes[0]), unique_sorted.index(modes[1])
        if abs(idx1 - idx2) == 1:
            avg_mode = (modes[0] + modes[1]) / 2
            return f"{avg_mode:.2f} (середнє суміжних {modes[0]:.2f} і {modes[1]:.2f}, частота: {max_freq})"

    modes_str = ", ".join(f"{m:.2f}" for m in modes)
    return f"Мультимодальна: [{modes_str}] (частота: {max_freq})"


def calculate_median(sorted_data: list[float]) -> float:
    """Обчислення медіани."""
    n = len(sorted_data)
    mid = n // 2
    if n % 2 == 1:
        return sorted_data[mid]
    return (sorted_data[mid - 1] + sorted_data[mid]) / 2


def statistical_analysis(prices: list[float]) -> None:
    """Статистичний аналіз та побудова гістограми за методичкою."""
    n = len(prices)
    sorted_x = sorted(prices)
    x_min, x_max = sorted_x[0], sorted_x[-1]

    # 1. Основні статистичні характеристики
    mean = sum(prices) / n
    median = calculate_median(sorted_x)
    mode_str = calculate_mode(prices)

    # Дисперсія (ділення на n при n > 30, або на n-1 при n <= 30)
    divisor = n if n > 30 else (n - 1)
    variance = sum((x - mean) ** 2 for x in prices) / divisor
    std_dev = math.sqrt(variance)

    print("=== ОСНОВНІ СТАТИСТИЧНІ ХАРАКТЕРИСТИКИ ===")
    print(f"Об'єм вибірки (n):                 {n}")
    print(f"Мінімальне значення (X1):          {x_min:.2f}")
    print(f"Максимальне значення (Xn):         {x_max:.2f}")
    print(f"Вибіркове середнє (X_avg):         {mean:.4f}")
    print(f"Медіана (Me):                      {median:.4f}")
    print(f"Мода (Mo):                         {mode_str}")
    print(f"Дисперсія (D):                     {variance:.4f}")
    print(f"Середнє квадратичне відх. (Sx):    {std_dev:.4f}\n")

    # 2. Групований статистичний ряд (формула Стерджеса)
    k = round(1 + math.log2(n))
    h = (x_max - x_min) / (k - 1)
    y_bounds = [x_min - h / 2 + i * h for i in range(k + 1)]

    frequencies = [0] * k
    for x in sorted_x:
        for i in range(k):
            if y_bounds[i] <= x < y_bounds[i + 1]:
                frequencies[i] += 1
                break
        else:
            # На випадок похибки округлення на правій межі
            frequencies[-1] += 1

    heights = [m / (n * h) for m in frequencies]

    print("=== ГРУПОВАНИЙ СТАТИСТИЧНИЙ РЯД ===")
    print(f"Кількість інтервалів (k): {k}")
    print(f"Крок інтервалу (h):       {h:.4f}\n")
    print(f"{'№':<4} {'Інтервал (Yi-1, Yi)':<24} {'Частота (Mi)':<15} {'Висота Mi/(n*h)':<15}")
    print("-" * 62)
    for i in range(k):
        interval_str = f"({y_bounds[i]:.2f}, {y_bounds[i+1]:.2f})"
        print(f"{i+1:<4} {interval_str:<24} {frequencies[i]:<15} {heights[i]:<15.6f}")

    # 3. Побудова гістограми
    centers = [(y_bounds[i] + y_bounds[i + 1]) / 2 for i in range(k)]

    plt.figure(figsize=(10, 6))
    plt.bar(centers, heights, width=h, edgecolor="black", color="#4C72B0", alpha=0.8)
    plt.xticks(y_bounds, [f"{y:.1f}" for y in y_bounds], rotation=45)
    plt.xlabel("Інтервали цін (£)")
    plt.ylabel("Щільність частоти Mi / (n * h)")
    plt.title(f"Гістограма розподілу цін товарів (n = {n}, k = {k})")
    plt.grid(axis="y", linestyle="--", alpha=0.6)
    plt.tight_layout()
    plt.savefig("histogram.png", dpi=150)
    plt.show()


if __name__ == "__main__":
    print("Завантаження даних...")
    products = parse_prices(pages=6)

    print(f"Успішно зібрано {len(products)} товарів. Перші 5 для прикладу:")
    for name, price in products[:5]:
        print(f"  - {name}: £{price:.2f}")
    print()

    prices_array = [price for _, price in products]
    statistical_analysis(prices_array)