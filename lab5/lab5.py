from itertools import combinations


def apriori_gen(prev_frequent: list[tuple[str, ...]], k: int) -> list[tuple[str, ...]]:
    """Генерація k-елементних кандидатів C_k із (k-1)-елементних частих наборів L_{k-1} + відсікання."""
    prev_set = set(prev_frequent)
    candidates = []
    n = len(prev_frequent)

    # Крок 4: Об'єднання наборів, у яких перші (k-2) елементи однакові
    for i in range(n):
        for j in range(i + 1, n):
            p, q = prev_frequent[i], prev_frequent[j]
            if p[: k - 2] == q[: k - 2]:
                candidate = tuple(sorted(set(p) | set(q)))
                # Крок 5: Перевірка, чи всі (k-1)-підмножини є частими (відсікання)
                if all(sub in prev_set for sub in combinations(candidate, k - 1)):
                    candidates.append(candidate)

    return sorted(set(candidates))


def run_apriori(
    transactions: list[set[str]],
    min_support: float = 0.3,
    min_confidence: float = 0.6,
) -> None:
    total_tx = len(transactions)
    all_frequent: dict[tuple[str, ...], float] = {}

    print(f"Всього транзакцій: {total_tx} | min_support = {min_support}\n")

    # ==========================================================
    # КРОК 1: 1-елементні кандидати (C1) та часті набори (L1)
    # ==========================================================
    unique_items = sorted({item for tx in transactions for item in tx})
    c1 = [(item,) for item in unique_items]

    k = 1
    candidates = c1

    while candidates:
        print(f"=== ЕТАП {k}: {k}-ЕЛЕМЕНТНІ НАБОРИ ===")
        print(f"{'№':<4} {'Набір':<45} {'К-сть':<7} {'Support':<8} {'Статус'}")
        print("-" * 78)

        frequent_k: list[tuple[str, ...]] = []
        for idx, cand in enumerate(candidates, 1):
            cand_set = set(cand)
            count = sum(1 for tx in transactions if cand_set.issubset(tx))
            supp = count / total_tx
            is_freq = supp >= min_support

            if is_freq:
                frequent_k.append(cand)
                all_frequent[cand] = supp

            status = "Частий" if is_freq else "-"
            name = "{" + ", ".join(cand) + "}"
            print(f"{idx:<4} {name:<45} {count:<7} {supp:<8.4f} {status}")

        print(f"-> Знайдено частих {k}-елементних наборів (L_{k}): {len(frequent_k)}\n")

        if not frequent_k:
            break

        k += 1
        candidates = apriori_gen(frequent_k, k)

    # ==========================================================
    # ПІДСУМКОВА МНОЖИНА ВСІХ ЧАСТИХ НАБОРІВ
    # ==========================================================
    print("=== РЕЗУЛЬТАТ: УСІ ЧАСТІ НАБОРИ ===")
    for itemset, supp in sorted(all_frequent.items(), key=lambda x: (len(x[0]), -x[1])):
        print(f"  {{{', '.join(itemset)}}} -> Supp = {supp:.4f}")

    # ==========================================================
    # ГЕНЕРАЦІЯ АСОЦІАТИВНИХ ПРАВИЛ (ДЛЯ ВИСНОВКІВ)
    # ==========================================================
    print(f"\n=== АСОЦІАТИВНІ ПРАВИЛА (min_confidence = {min_confidence}) ===")
    rules_found = False
    for itemset, supp_ab in all_frequent.items():
        if len(itemset) < 2:
            continue
        for r in range(1, len(itemset)):
            for antecedent in combinations(itemset, r):
                consequent = tuple(sorted(set(itemset) - set(antecedent)))
                conf = supp_ab / all_frequent[antecedent]
                if conf >= min_confidence:
                    rules_found = True
                    ant_str = "{" + ", ".join(antecedent) + "}"
                    cons_str = "{" + ", ".join(consequent) + "}"
                    print(f"  {ant_str} => {cons_str} | Supp = {supp_ab:.4f}, Conf = {conf:.4f}")

    if not rules_found:
        print("  Правил із заданим порогом достовірності не знайдено.")


if __name__ == "__main__":
    # Варіант 1 (14 транзакцій)
    raw_transactions = [
        ["капуста", "перець", "кукурудза"],
        ["спаржа", "кабачки", "кукурудза"],
        ["кукурудза", "помідори", "квасоля", "кабачки"],
        ["перець", "кукурудза", "помідори", "квасоля"],
        ["квасоля", "спаржа", "капуста"],
        ["кабачки", "спаржа", "квасоля", "помідори"],
        ["помідори", "кукурудза"],
        ["капуста", "помідори", "перець"],
        ["кабачки", "спаржа", "квасоля"],
        ["квасоля", "кукурудза"],
        ["перець", "капуста", "квасоля", "кабачки"],
        ["спаржа", "квасоля", "кабачки"],
        ["кабачки", "кукурудза", "спаржа", "квасоля"],
        ["кукурудза", "перець", "помідори", "квасоля", "капуста"],
    ]

    transactions_data = [set(tx) for tx in raw_transactions]
    run_apriori(transactions_data, min_support=0.3, min_confidence=0.6)