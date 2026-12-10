import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

SEED = 11
AS_OF = date(2026, 11, 30)
DATA = Path("data")

random.seed(SEED)


def main():
    employees = pd.read_csv(DATA / "employees.csv", dtype=str)
    accounts = pd.read_csv(DATA / "accounts.csv", dtype=str)
    planted_issues = pd.read_csv(DATA / "planted_issues.csv", dtype=str)
    apps = pd.read_csv(DATA / "applications.csv", dtype=str)
    app_ids = list(apps["app_id"])

    # Leave out anyone already involved in an earlier planted problem
    busy = {key.split("|")[0] for key in planted_issues["key"]}
    pool = employees[(employees["status"] == "Active") & ~employees["employee_id"].isin(busy)]
    candidates = list(pool.loc[pool["department"] != "IT", "employee_id"])
    random.shuffle(candidates)
    creep, outliers, conflicts = candidates[:8], candidates[8:14], candidates[14:24]

    rows = {(r["employee_id"], r["app_id"]): r for r in accounts.to_dict("records")}
    next_id = max(int(a[2:]) for a in accounts["account_id"]) + 1

    def upsert(emp_id, app_id, role):
        nonlocal next_id
        last_login = (AS_OF - timedelta(days=random.randint(0, 30))).isoformat()
        key = (emp_id, app_id)
        if key in rows:
            rows[key].update(role=role, status="Active", last_login=last_login)
        else:
            rows[key] = {
                "account_id": f"AC{next_id:05d}", "employee_id": emp_id, "app_id": app_id,
                "role": role, "last_login": last_login, "status": "Active",
            }
            next_id += 1

    planted = []
    for emp_id in creep:
        for app_id in random.sample(app_ids, 6):
            upsert(emp_id, app_id, "Admin")
        planted.append(("privilege_creep", emp_id))
    for emp_id in outliers:
        for app_id in app_ids:
            upsert(emp_id, app_id, random.choice(["Read", "Write"]))
        planted.append(("access_outlier", emp_id))
    for emp_id in conflicts:
        upsert(emp_id, "APP01", "Admin")
        upsert(emp_id, "APP02", "Admin")
        planted.append(("sod_conflict", emp_id))

    extended = pd.DataFrame(rows.values()).sort_values("account_id")
    extended.to_csv(DATA / "accounts_extended.csv", index=False)
    pd.DataFrame(planted, columns=["pattern", "employee_id"]).to_csv(
        DATA / "planted_patterns.csv", index=False)

    print(f"accounts before: {len(accounts)}")
    print(f"accounts after:  {len(extended)}")
    print(pd.DataFrame(planted, columns=["pattern", "employee_id"])["pattern"].value_counts())


if __name__ == "__main__":
    main()
    