from pathlib import Path

import pandas as pd

CREEP_ADMIN_ROLES = 3     # Admin on this many applications or more
OUTLIER_Z = 3.0           # standard deviations above the average account count
SOD_PAIR = {"APP01", "APP02"}  # Payroll and General Ledger


def load(data_dir="data"):
    d = Path(data_dir)
    employees = pd.read_csv(d / "employees.csv")
    accounts = pd.read_csv(d / "accounts_extended.csv", parse_dates=["last_login"])
    return employees, accounts


def employee_profile(employees, accounts) -> pd.DataFrame:
    """One row per active employee: how many accounts, how many Admin roles, and where."""
    active = employees[employees["status"] == "Active"]
    live = accounts[
        (accounts["status"] == "Active") & accounts["employee_id"].isin(active["employee_id"])
    ]
    counts = live.groupby("employee_id").agg(
        n_accounts=("app_id", "nunique"),
        n_admin=("role", lambda s: int((s == "Admin").sum())),
    )
    admin_apps = live[live["role"] == "Admin"].groupby("employee_id")["app_id"].agg(set)

    profile = active.merge(counts, on="employee_id", how="left")
    profile["n_accounts"] = profile["n_accounts"].fillna(0).astype(int)
    profile["n_admin"] = profile["n_admin"].fillna(0).astype(int)
    profile["admin_apps"] = profile["employee_id"].map(admin_apps).apply(
        lambda v: v if isinstance(v, set) else set()
    )
    mean, std = profile["n_accounts"].mean(), profile["n_accounts"].std()
    profile["account_z"] = (profile["n_accounts"] - mean) / std
    return profile


def find_privilege_creep(profile):
    """Non-IT staff who hold Admin on many applications."""
    return profile[(profile["department"] != "IT") & (profile["n_admin"] >= CREEP_ADMIN_ROLES)]


def find_access_outliers(profile):
    """Employees with far more accounts than their peers, without piling up Admin roles."""
    return profile[(profile["account_z"] >= OUTLIER_Z) & (profile["n_admin"] < CREEP_ADMIN_ROLES)]


def find_sod_conflicts(profile):
    """Non-IT staff with Admin on both Payroll and General Ledger."""
    return profile[
        (profile["department"] != "IT") & profile["admin_apps"].apply(lambda s: SOD_PAIR <= s)
    ]


def build_findings(profile) -> pd.DataFrame:
    parts = []
    for pattern, severity, rows, detail in [
        ("privilege_creep", "High", find_privilege_creep(profile),
         lambda r: f"Admin on {r.n_admin} applications"),
        ("sod_conflict", "High", find_sod_conflicts(profile),
         lambda r: "Admin on both Payroll and General Ledger"),
        ("access_outlier", "Medium", find_access_outliers(profile),
         lambda r: f"{r.n_accounts} accounts (z-score {r.account_z:.1f})"),
    ]:
        part = rows[["employee_id", "name", "department", "n_accounts", "n_admin"]].copy()
        part.insert(0, "pattern", pattern)
        part.insert(1, "severity", severity)
        part["detail"] = [detail(r) for r in rows.itertuples()]
        parts.append(part)
    return pd.concat(parts).sort_values(["severity", "pattern", "employee_id"]).reset_index(drop=True)


def run(data_dir="data", out_dir="output") -> pd.DataFrame:
    employees, accounts = load(data_dir)
    findings = build_findings(employee_profile(employees, accounts))
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    findings.to_csv(out / "findings.csv", index=False)
    return findings


if __name__ == "__main__":
    findings = run()
    planted = pd.read_csv("data/planted_patterns.csv")
    print(f"{'pattern':<17}{'found':>6}{'planted':>9}{'planted found':>15}")
    for pattern in ["privilege_creep", "sod_conflict", "access_outlier"]:
        found = set(findings.loc[findings["pattern"] == pattern, "employee_id"])
        plant = set(planted.loc[planted["pattern"] == pattern, "employee_id"])
        print(f"{pattern:<17}{len(found):>6}{len(plant):>9}{len(found & plant):>15}")
        