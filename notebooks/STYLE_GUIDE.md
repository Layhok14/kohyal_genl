# Team Notebook Style Guide

Use this **5-stage layout** for every analysis notebook in `notebooks/` so all team notebooks look consistent and merge cleanly into the final report.

---

## Standard 5-Stage Section Order

Every notebook uses the same top-level headings:

```markdown
## 1. Setup & Data Cleaning
## 2. Descriptive Statistics & EDA
## 3. Assumption Checks
## 4. Inferential Tests
## 5. Summary & Limitations
```

| Stage | What goes here | What does NOT go here |
|---|---|---|
| **1. Setup & Data Cleaning** | Imports, `DATA` root finder, plot style, constants (`ALPHA = 0.05`), load `data/cleaned/*.csv`, drop `is_suspect == True`, filter date range, create helper columns (`region_group`, etc.) | Hypothesis tests, charts |
| **2. Descriptive Statistics & EDA** | Missing values / unit checks, summary tables (`n`, `mean`, `std`, `median`, `iqr`, `skew`), boxplots, histograms, line plots, stacked % bar charts | `p`-values, hypothesis test results |
| **3. Assumption Checks** | Independence caveat (by design), **residuals** Shapiro–Wilk + Q–Q plot, Levene's test + SD ratio (`largest SD < 2× smallest SD`), Chi-square expected cell counts (`≥ 5`). End with a 1-line decision from the lecture tree | Running tests whose assumptions failed |
| **4. Inferential Tests** | State $H_0 / H_1$ ($\alpha = 0.05$), run **the chosen test only** + post-hoc (if significant) + **effect size** | Redundant parametric tests after failing assumptions |
| **5. Summary & Limitations** | Standard `summary_df` table (exact columns below) + bullet list of limitations | New code or new exploratory plots |

---

## Shared Constants, Visualization Theme & Conventions

Copy this block into **Section 1** of every notebook so font sizes, colors, legends, and spacing stay identical when notebooks are merged into the final report:

```python
DATA = next(
    p for p in [Path.cwd(), *Path.cwd().parents]
    if (p / "data/cleaned").exists()
)

BLUE, ORANGE, AQUA, GRAY, INK = "#2563EB", "#D95F02", "#0D9488", "#64748B", "#0F172A"
FONT_TITLE, FONT_SUBTITLE, FONT_LABEL, FONT_TICK, FONT_LEGEND, FONT_ANNOT, FONT_CAPTION = 12, 9.5, 10, 9, 9, 8.5, 8

plt.rcParams.update({
    "figure.dpi": 110,
    "figure.figsize": (10, 4.8),
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
    "font.size": FONT_TICK,
    "axes.titlesize": FONT_TITLE,
    "axes.titleweight": "bold",
    "axes.titlecolor": INK,
    "axes.titlepad": 22,
    "axes.labelsize": FONT_LABEL,
    "axes.labelcolor": "#1E293B",
    "axes.labelpad": 8,
    "axes.edgecolor": "#CBD5E1",
    "axes.linewidth": 0.9,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "axes.axisbelow": True,
    "grid.color": "#CBD5E1",
    "grid.alpha": 0.45,
    "grid.linewidth": 0.7,
    "xtick.labelsize": FONT_TICK,
    "ytick.labelsize": FONT_TICK,
    "xtick.color": "#334155",
    "ytick.color": "#334155",
    "legend.fontsize": FONT_LEGEND,
    "legend.frameon": False,
})

ALPHA = 0.05
RNG = np.random.default_rng(42)
```

### Plot standards
- Use **neutral descriptive titles** in notebooks (e.g., *"Price per kg by Food Category (2020–2026)"*), with a gray subtitle giving scope, `n`, and unit — save insight/headline titles for slides if desired.
- Always label axes with human-readable names and units (never raw column names like `price_khr`).
- Keep legends borderless (`frameon=False`) and include a bottom source caption on every figure.

### Data hygiene rules
- Always read from `data/cleaned/` (never `data/raw/` or `data/processed/` except minimum wage verification).
- Drop **`is_suspect == True`** (likely typing errors) and print how many rows were dropped.
- **Keep `is_outlier == True`** in statistical tests (use `showfliers=False` visually in boxplots if needed, and label the plot `"outliers hidden visually"`).
- Never average mixed units (`kg`, `L`, `piece`) together.
- For `market_prices.csv` regional/province comparisons, filter to `year >= 2020`.
- Remember: `burden_tier` is computed **within `(commodity, price_type)`**, so do **not** test `burden_tier` against `category` or `price_type`.

---

## Shared Summary Table Format (Section 5)

Every notebook should end with a `summary_df` DataFrame using **these exact 6 column names**, so we can concatenate them with `pd.concat(...)` for the final report:

| Column | Example |
|---|---|
| `Research Question` | `RQ2: Food categories (kg only)` |
| `Test` | `Kruskal–Wallis (+ Dunn post-hoc)` |
| `Statistic` | `H = 42,123.45 (df=4)` |
| `p-value` | `0.00e+00` |
| `Effect size` | `ε² = 0.583` |
| `Decision (α=0.05)` | `Reject H0` |

---

## File Naming
- One notebook per objective or part: `obj01_trends.ipynb`, `obj02_part1.ipynb`, `obj02_part2.ipynb`, `obj03_purchasing_power.ipynb`.
- Reference notebook implementing this style: [`obj02_part2.ipynb`](./obj02_part2.ipynb).
