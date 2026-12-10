# Access Anomaly Findings Report

**Prepared for:** Security and Compliance leadership
**Scope:** User access across 8 business applications, 400 employees
**Data:** Synthetic. As of 30 November 2026.

## Summary

Beyond the standard access-review exceptions, a pattern analysis found three kinds of risky access that a simple rule list misses. In total it flagged **8 employees with privilege creep, 13 with a segregation-of-duties conflict, and 6 access outliers.** The first two are high severity and should be reviewed first.

![Findings by pattern](findings_by_pattern.png)

## What we found

### 1. Privilege creep (8 employees, High)

**What it is:** Non-IT employees holding Admin rights on several applications at once.
**Why it matters:** In this data, ordinary non-IT staff hold no Admin roles. These people hold Admin on six applications each. Admin rights let a person change settings, data, and other users' access, so a compromised or careless account has far greater reach.
**Recommended action:** Review each person's role. Remove Admin where it isn't needed, and record a business reason where it is.

### 2. Segregation-of-duties conflicts (13 employees, High)

**What it is:** One person with Admin on both **Payroll** and **General Ledger**.
**Why it matters:** The same person could, in theory, set up a payment and record or hide it. Separating those duties is a basic financial control, and auditors check for it.
**Note:** Ten conflicts were planted on purpose. Three more arose because privilege-creep employees were granted Admin on many applications, and some happened to include both. They are genuine conflicts, and fixing privilege creep removes them.
**Recommended action:** Remove one of the two Admin roles from each person, or add a documented compensating control such as an independent approval step.

### 3. Access outliers (6 employees, Medium)

**What it is:** Employees with an account on **all 8 applications**. Most employees have between 2 and 5.
**Why it matters:** These people use read and write access only, so a rule that looks for Admin rights would never flag them. Broad access that isn't needed enlarges what an attacker could reach, and it is a common sign that old access was never removed after a role change.
**Method:** An employee is flagged when their account count is at least 3 standard deviations above the company average.
**Recommended action:** Ask each manager to confirm that the access matches the person's current job.

![Accounts per employee](accounts_distribution.png)

## Where the risk sits

Findings appear in every department except IT. IT is excluded from these rules because broad administrative access is part of the job there, which is itself a reason to monitor IT accounts through a separate control.

![Findings by department](findings_by_department.png)

## Recommended next steps

| Priority | Action | Owner |
|---|---|---|
| 1 | Review and remove unneeded Admin rights for the 8 privilege-creep employees | Application owners |
| 2 | Resolve the 13 Payroll and General Ledger conflicts | Finance Systems |
| 3 | Ask managers to confirm access for the 6 outliers | Department managers |
| 4 | Re-run this analysis every quarter and track whether counts fall | Security analyst |

## Method and limits

- Findings come from the employee profile in `detect.py`: accounts per person, Admin roles per person, and the roles held on each application.
- The thresholds (3 or more Admin roles, 3 standard deviations) are starting points and should be tuned on real data.
- A flag is a reason to look, not proof of wrongdoing. Every finding needs a human review.
- All data is synthetic, so no conclusions apply to a real organization.