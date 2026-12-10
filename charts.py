from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # draw to files, no window needed
import matplotlib.pyplot as plt
import pandas as pd

import detect

NAVY, RED, AMBER, TEAL, GRAY = "#1F3A5F", "#D64545", "#F2A541", "#2A9D8F", "#9CA3AF"
LABELS = {
    "privilege_creep": "Privilege creep",
    "sod_conflict": "Segregation-of-duties conflict",
    "access_outlier": "Access outlier",
}
COLORS = {"privilege_creep": RED, "sod_conflict": NAVY, "access_outlier": AMBER}


def style(ax, title):
    ax.set_title(title, loc="left", fontsize=13, fontweight="bold", color=NAVY)
    ax.spines[["top", "right"]].set_visible(False)


def chart_by_pattern(findings, out):
    counts = findings["pattern"].value_counts().reindex(LABELS).fillna(0)
    fig, ax = plt.subplots(figsize=(8, 4))
    bars = ax.barh([LABELS[p] for p in counts.index], counts.values,
                   color=[COLORS[p] for p in counts.index])
    ax.bar_label(bars, padding=3)
    ax.invert_yaxis()
    ax.set_xlabel("Employees flagged")
    style(ax, "Findings by pattern")
    fig.tight_layout()
    fig.savefig(out / "findings_by_pattern.png", dpi=150)
    plt.close(fig)


def chart_accounts_distribution(profile, findings, out):
    threshold = profile["n_accounts"].mean() + detect.OUTLIER_Z * profile["n_accounts"].std()
    flagged = set(findings.loc[findings["pattern"] == "access_outlier", "employee_id"])
    normal = profile[~profile["employee_id"].isin(flagged)]["n_accounts"]
    odd = profile[profile["employee_id"].isin(flagged)]["n_accounts"]

    bins = range(0, int(profile["n_accounts"].max()) + 2)
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.hist(normal, bins=bins, color=GRAY, label="Other employees", align="left", rwidth=0.9)
    ax.hist(odd, bins=bins, color=AMBER, label="Flagged outliers", align="left", rwidth=0.9)
    ax.axvline(threshold - 0.5, color=RED, linestyle="--", linewidth=1.5,
               label=f"Threshold (mean + {detect.OUTLIER_Z:.0f} std)")
    ax.set_xlabel("Accounts per employee")
    ax.set_ylabel("Employees")
    ax.legend(frameon=False)
    style(ax, "Accounts per employee")
    fig.tight_layout()
    fig.savefig(out / "accounts_distribution.png", dpi=150)
    plt.close(fig)


def chart_by_department(findings, out):
    table = findings.pivot_table(index="department", columns="pattern",
                                 values="employee_id", aggfunc="count", fill_value=0)
    table = table.reindex(columns=list(LABELS), fill_value=0)
    table = table.loc[table.sum(axis=1).sort_values().index]

    fig, ax = plt.subplots(figsize=(8, 4.5))
    left = pd.Series(0, index=table.index)
    for pattern in table.columns:
        ax.barh(table.index, table[pattern], left=left, color=COLORS[pattern], label=LABELS[pattern])
        left += table[pattern]
    ax.set_xlabel("Employees flagged")
    ax.legend(frameon=False, loc="lower right")
    style(ax, "Findings by department")
    fig.tight_layout()
    fig.savefig(out / "findings_by_department.png", dpi=150)
    plt.close(fig)


def run(data_dir="data", out_dir="docs"):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    employees, accounts = detect.load(data_dir)
    profile = detect.employee_profile(employees, accounts)
    findings = detect.build_findings(profile)
    chart_by_pattern(findings, out)
    chart_accounts_distribution(profile, findings, out)
    chart_by_department(findings, out)
    return sorted(p.name for p in out.glob("*.png"))


if __name__ == "__main__":
    for name in run():
        print("created", name)
        