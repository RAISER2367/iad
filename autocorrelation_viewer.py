import math
import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

# Вихідні дані Варіанту №1 (використовуються за замовчуванням, якщо файл не вибрано)
DEFAULT_Y = [912, 613, 323, 867, 153, 567, 732, 643, 136, 98, 421, 109, 159, 73, 64, 873]


def pearson_correl(x, y):
    """Точний аналог функції Excel CORREL(x, y)."""
    n = len(x)
    if n < 2:
        return 0.0
    mx = sum(x) / n
    my = sum(y) / n
    num = sum((a - mx) * (b - my) for a, b in zip(x, y))
    den_x = sum((a - mx) ** 2 for a in x)
    den_y = sum((b - my) ** 2 for b in y)
    den = math.sqrt(den_x * den_y)
    return num / den if den != 0 else 0.0


def compute_autocorrelation(y_values, max_lag=5):
    """Обчислює всі проміжні та підсумкові таблиці автокореляції."""
    n = len(y_values)
    mean_y = sum(y_values) / n
    d = [y - mean_y for y in y_values]
    d2 = [val ** 2 for val in d]
    s0 = sum(d2)

    # Проміжні рядки таблиці
    rows = []
    lag_sums = [0.0] * max_lag
    for i in range(n):
        lag_prods = []
        for lag in range(1, max_lag + 1):
            if i + lag < n:
                prod = d[i] * d[i + lag]
                lag_sums[lag - 1] += prod
                lag_prods.append(prod)
            else:
                lag_prods.append(None)
        rows.append({
            "t": i + 1,
            "y": y_values[i],
            "d": d[i],
            "d2": d2[i],
            "prods": lag_prods,
        })

    # Підсумкова таблиця коефіцієнтів r_L
    summary_rows = []
    for lag in range(1, max_lag + 1):
        pairs = n - lag
        num = lag_sums[lag - 1]
        r_l = num / s0 if s0 != 0 else 0.0
        correl = pearson_correl(y_values[:n - lag], y_values[lag:])
        summary_rows.append({
            "lag": lag,
            "pairs": pairs,
            "num": num,
            "s0": s0,
            "r_l": r_l,
            "correl": correl,
        })

    return {
        "n": n,
        "sum_y": sum(y_values),
        "mean_y": mean_y,
        "sum_d": sum(d),
        "s0": s0,
        "lag_sums": lag_sums,
        "rows": rows,
        "summary_rows": summary_rows,
    }


def load_y_from_excel(filepath):
    """Зчитує значення Yₜ з Excel-файлу (стовпець B, рядки 7..22 або до кінця ряду)."""
    import openpyxl

    wb = openpyxl.load_workbook(filepath, data_only=True)
    ws = wb.active
    y_vals = []
    for r in range(7, ws.max_row + 1):
        t_cell = ws.cell(r, 1).value
        y_cell = ws.cell(r, 2).value
        if isinstance(t_cell, (int, float)) and isinstance(y_cell, (int, float)):
            y_vals.append(float(y_cell))
        elif y_vals:
            break
    if len(y_vals) < 6:
        raise ValueError("Не вдалося знайти числовий ряд Yₜ у стовпці B (рядки 7..22).")
    return y_vals


class AutocorrelationApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Варіант №1 — Завдання 2: Коефіцієнти автокореляції (L = 1..5)")
        self.geometry("1260x860")
        self.minsize(1080, 740)
        self.configure(bg="#F1F5F9")

        self.y_values = list(DEFAULT_Y)
        self.source_label = "Вбудовані дані (Варіант №1)"

        # Якщо поруч лежить ваш відредагований файл — підхопимо його автоматично
        auto_file = "IAD_Variant_1_Task_2_Autocorrelation_2.xlsx"
        if os.path.exists(auto_file):
            try:
                self.y_values = load_y_from_excel(auto_file)
                self.source_label = f"Файл: {auto_file}"
            except Exception:
                pass

        self._setup_styles()
        self._build_ui()
        self.refresh_all()

    def _setup_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure(
            "Custom.Treeview",
            background="#FFFFFF",
            foreground="#0F172A",
            rowheight=24,
            fieldbackground="#FFFFFF",
            font=("Calibri", 10),
            bordercolor="#CBD5E1",
            borderwidth=1,
        )
        style.configure(
            "Custom.Treeview.Heading",
            background="#334155",
            foreground="#FFFFFF",
            font=("Calibri", 10, "bold"),
            relief="flat",
            padding=(4, 6),
        )
        style.map("Custom.Treeview.Heading", background=[("active", "#1E293B")])
        style.map("Custom.Treeview", background=[("selected", "#DBEAFE")], foreground=[("selected", "#0F172A")])

    def _build_ui(self):
        # Верхня темна шапка (як рядок 1 у вашому Excel)
        header = tk.Frame(self, bg="#1E293B", height=48)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="Варіант №1 — Завдання 2: Обчислення коефіцієнтів автокореляції (L = 1..5)",
            bg="#1E293B",
            fg="#FFFFFF",
            font=("Calibri", 14, "bold"),
            padx=16,
        ).pack(side="left", fill="y")

        btn_open = tk.Button(
            header,
            text="Відкрити .xlsx",
            command=self.open_excel_dialog,
            bg="#2563EB",
            fg="#FFFFFF",
            activebackground="#1D4ED8",
            activeforeground="#FFFFFF",
            font=("Calibri", 10, "bold"),
            relief="flat",
            padx=12,
            pady=4,
            cursor="hand2",
        )
        btn_open.pack(side="right", padx=16, pady=9)

        self.lbl_source = tk.Label(
            header,
            text=self.source_label,
            bg="#1E293B",
            fg="#CBD5E1",
            font=("Calibri", 9, "italic"),
        )
        self.lbl_source.pack(side="right", padx=8)

        # Основний контейнер
        main = tk.Frame(self, bg="#F1F5F9", padx=14, pady=10)
        main.pack(fill="both", expand=True)

        # Блок зведених параметрів (як рядок 3 у вашому Excel)
        params_frame = tk.Frame(main, bg="#EFF6FF", highlightbackground="#CBD5E1", highlightthickness=1)
        params_frame.pack(fill="x", pady=(0, 10))

        self.lbl_mean = tk.Label(
            params_frame, bg="#EFF6FF", fg="#0F172A", font=("Calibri", 11, "bold"), padx=14, pady=8
        )
        self.lbl_mean.pack(side="left")

        self.lbl_s0 = tk.Label(
            params_frame, bg="#EFF6FF", fg="#0F172A", font=("Calibri", 11, "bold"), padx=24, pady=8
        )
        self.lbl_s0.pack(side="left")

        self.lbl_n = tk.Label(
            params_frame, bg="#EFF6FF", fg="#0F172A", font=("Calibri", 11, "bold"), padx=14, pady=8
        )
        self.lbl_n.pack(side="right")

        # Секція 1: Таблиця проміжних обчислень
        tk.Label(
            main,
            text="Таблиця проміжних обчислень відхилень та добутків",
            bg="#F1F5F9",
            fg="#1E293B",
            font=("Calibri", 11, "bold"),
            anchor="w",
        ).pack(fill="x", pady=(0, 4))

        top_table_frame = tk.Frame(main, bg="#F1F5F9")
        top_table_frame.pack(fill="both", expand=True, pady=(0, 10))

        cols_main = ("t", "y", "d", "d2", "l1", "l2", "l3", "l4", "l5")
        headers_main = [
            "T(c)",
            "Yₜ",
            "dₜ = Yₜ - Ȳ",
            "dₜ² = (Yₜ - Ȳ)²",
            "dₜ · dₜ₊₁ (L=1)",
            "dₜ · dₜ₊₂ (L=2)",
            "dₜ · dₜ₊₃ (L=3)",
            "dₜ · dₜ₊₄ (L=4)",
            "dₜ · dₜ₊₅ (L=5)",
        ]

        self.tree_main = ttk.Treeview(
            top_table_frame, columns=cols_main, show="headings", style="Custom.Treeview", height=12
        )
        widths_main = [70, 95, 125, 145, 145, 145, 145, 145, 145]
        for col, h_text, w in zip(cols_main, headers_main, widths_main):
            self.tree_main.heading(col, text=h_text)
            self.tree_main.column(col, width=w, anchor="center" if col == "t" else "e", stretch=True)

        self.tree_main.tag_configure("even", background="#F8FAFC")
        self.tree_main.tag_configure("odd", background="#FFFFFF")
        self.tree_main.tag_configure("total", background="#E2E8F0", font=("Calibri", 10, "bold"))

        scroll_y = ttk.Scrollbar(top_table_frame, orient="vertical", command=self.tree_main.yview)
        self.tree_main.configure(yscrollcommand=scroll_y.set)
        self.tree_main.pack(side="left", fill="both", expand=True)
        scroll_y.pack(side="right", fill="y")

        # Нижня частина: ліворуч підсумкова таблиця r_L, праворуч корелограма ACF
        bottom_frame = tk.Frame(main, bg="#F1F5F9")
        bottom_frame.pack(fill="x", pady=(2, 0))

        left_res = tk.Frame(bottom_frame, bg="#F1F5F9")
        left_res.pack(side="left", fill="both", expand=True, padx=(0, 12))

        tk.Label(
            left_res,
            text="Підсумкова таблиця коефіцієнтів автокореляції r_L",
            bg="#F1F5F9",
            fg="#1E293B",
            font=("Calibri", 11, "bold"),
            anchor="w",
        ).pack(fill="x", pady=(0, 4))

        cols_res = ("lag", "pairs", "num", "s0", "r_l", "correl")
        headers_res = [
            "Лаг L",
            "К-сть пар (N - L)",
            "Чисельник Σ(dₜ·dₜ₊ₗ)",
            "Знаменник S₀ = Σ(dₜ²)",
            "Коефіцієнт r_L",
            "Перевірка CORREL",
        ]

        self.tree_res = ttk.Treeview(
            left_res, columns=cols_res, show="headings", style="Custom.Treeview", height=5
        )
        widths_res = [65, 115, 145, 145, 125, 125]
        for col, h_text, w in zip(cols_res, headers_res, widths_res):
            self.tree_res.heading(col, text=h_text)
            anchor = "center" if col in ("lag", "pairs") else "e"
            self.tree_res.column(col, width=w, anchor=anchor, stretch=True)

        self.tree_res.tag_configure("even", background="#F8FAFC")
        self.tree_res.tag_configure("odd", background="#FFFFFF")
        self.tree_res.pack(fill="x")

        tk.Label(
            left_res,
            text="Примітка: r_L = Σ(dₜ·dₜ₊ₗ) / Σ(dₜ²) — класична формула вибіркової автокореляції; CORREL — функція Пірсона для зсунутих підрядів.",
            bg="#F1F5F9",
            fg="#475569",
            font=("Calibri", 9, "italic"),
            wraplength=700,
            justify="left",
            anchor="w",
        ).pack(fill="x", pady=(6, 0))

        # Праворуч графік корелограми (ACF)
        right_chart = tk.Frame(bottom_frame, bg="#FFFFFF", highlightbackground="#CBD5E1", highlightthickness=1)
        right_chart.pack(side="right", fill="y")

        self.fig = Figure(figsize=(4.6, 2.55), dpi=100, facecolor="#FFFFFF")
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.fig, master=right_chart)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=4, pady=4)

    def open_excel_dialog(self):
        path = filedialog.askopenfilename(
            title="Виберіть Excel-файл із даними",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
        )
        if not path:
            return
        try:
            self.y_values = load_y_from_excel(path)
            self.source_label = f"Файл: {os.path.basename(path)}"
            self.lbl_source.config(text=self.source_label)
            self.refresh_all()
        except Exception as exc:
            messagebox.showerror("Помилка читання файлу", str(exc))

    def refresh_all(self):
        res = compute_autocorrelation(self.y_values, max_lag=5)

        self.lbl_mean.config(text=f"Середнє значення ряду (Ȳ):  {res['mean_y']:.4f}")
        self.lbl_s0.config(text=f"Сума квадратів відхилень S₀ = Σ(Yₜ - Ȳ)²:  {res['s0']:,.4f}")
        self.lbl_n.config(text=f"Кількість N:  {res['n']}")

        # Очищення та заповнення основної таблиці
        for item in self.tree_main.get_children():
            self.tree_main.delete(item)

        for idx, row in enumerate(res["rows"]):
            tag = "even" if idx % 2 == 1 else "odd"
            prods_fmt = [f"{p:,.4f}" if p is not None else "—" for p in row["prods"]]
            values = (
                row["t"],
                f"{row['y']:,.0f}" if float(row["y"]).is_integer() else f"{row['y']:,.4f}",
                f"{row['d']:.4f}",
                f"{row['d2']:,.4f}",
                *prods_fmt,
            )
            self.tree_main.insert("", "end", values=values, tags=(tag,))

        # Підсумковий рядок Σ (Сума)
        tot_values = (
            "Σ (Сума)",
            f"{res['sum_y']:,.0f}" if float(res["sum_y"]).is_integer() else f"{res['sum_y']:,.4f}",
            f"{res['sum_d']:.4f}",
            f"{res['s0']:,.4f}",
            *[f"{s:,.4f}" for s in res["lag_sums"]],
        )
        self.tree_main.insert("", "end", values=tot_values, tags=("total",))

        # Очищення та заповнення таблиці коефіцієнтів
        for item in self.tree_res.get_children():
            self.tree_res.delete(item)

        for idx, srow in enumerate(res["summary_rows"]):
            tag = "even" if idx % 2 == 1 else "odd"
            values = (
                srow["lag"],
                srow["pairs"],
                f"{srow['num']:,.4f}",
                f"{srow['s0']:,.4f}",
                f"{srow['r_l']:.4f}",
                f"{srow['correl']:.4f}",
            )
            self.tree_res.insert("", "end", values=values, tags=(tag,))

        # Оновлення графіка корелограми
        self.ax.clear()
        lags = [s["lag"] for s in res["summary_rows"]]
        r_vals = [s["r_l"] for s in res["summary_rows"]]

        bars = self.ax.bar(lags, r_vals, color="#2563EB", width=0.52, edgecolor="#1E40AF")
        self.ax.axhline(0, color="#64748B", linewidth=0.9)
        self.ax.set_title("Корелограма (ACF): коефіцієнти r_L", fontsize=10, fontweight="bold", color="#1E293B")
        self.ax.set_xlabel("Лаг L", fontsize=9, color="#334155")
        self.ax.set_ylabel("r_L", fontsize=9, color="#334155")
        self.ax.set_xticks(lags)
        self.ax.tick_params(axis="both", labelsize=8.5)
        self.ax.grid(axis="y", linestyle="--", alpha=0.45, color="#CBD5E1")
        self.ax.set_ylim(min(-0.08, min(r_vals) - 0.04), max(0.24, max(r_vals) + 0.05))

        for bar, val in zip(bars, r_vals):
            y_pos = val + 0.008 if val >= 0 else val - 0.022
            self.ax.text(
                bar.get_x() + bar.get_width() / 2,
                y_pos,
                f"{val:.4f}",
                ha="center",
                va="bottom" if val >= 0 else "top",
                fontsize=8,
                fontweight="bold",
                color="#0F172A",
            )

        self.fig.tight_layout()
        self.canvas.draw()


if __name__ == "__main__":
    app = AutocorrelationApp()
    app.mainloop()