"""
generate_data.py
Builds a synthetic general ledger for a fictional company, "Ridgeline Supply Co.",
for fiscal year 2025 (Jan 1 - Dec 31, 2025).

Outputs (data/raw/):
    chart_of_accounts.csv, users.csv, role_account_access.csv,
    holidays.csv, trial_balance.csv, gl_lines.csv
Hidden output (data/answer_key/):
    answer_key.csv  <- do NOT open until Phase 5

Run from the je-testing folder:  python scripts/generate_data.py
"""

import csv
import math
import random
from datetime import date, datetime, timedelta
from pathlib import Path

random.seed(2401)  # fixed seed = same data every run (reproducible, like an audit workpaper)

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
KEY = ROOT / "data" / "answer_key"
FY_START, FY_END = date(2025, 1, 1), date(2025, 12, 31)

# ---------------------------------------------------------------------------
# 1. Reference data
# ---------------------------------------------------------------------------
# (account_id, name, type, normal_balance)
COA = [
    (1000, "Cash - Operating", "Asset", "Debit"),
    (1010, "Cash - Payroll", "Asset", "Debit"),
    (1100, "Accounts Receivable", "Asset", "Debit"),
    (1150, "Allowance for Doubtful Accounts", "Asset", "Credit"),
    (1200, "Inventory", "Asset", "Debit"),
    (1300, "Prepaid Insurance", "Asset", "Debit"),
    (1500, "Equipment", "Asset", "Debit"),
    (1510, "Accumulated Depreciation - Equipment", "Asset", "Credit"),
    (1900, "Suspense", "Asset", "Debit"),
    (2000, "Accounts Payable", "Liability", "Credit"),
    (2100, "Accrued Liabilities", "Liability", "Credit"),
    (2110, "Accrued Payroll", "Liability", "Credit"),
    (2200, "Payroll Taxes Payable", "Liability", "Credit"),
    (2300, "Sales Tax Payable", "Liability", "Credit"),
    (2500, "Notes Payable", "Liability", "Credit"),
    (3000, "Common Stock", "Equity", "Credit"),
    (3100, "Retained Earnings", "Equity", "Credit"),
    (4000, "Sales Revenue", "Revenue", "Credit"),
    (4100, "Service Revenue", "Revenue", "Credit"),
    (4900, "Sales Returns and Allowances", "Revenue", "Debit"),
    (5000, "Cost of Goods Sold", "Expense", "Debit"),
    (6000, "Salaries Expense", "Expense", "Debit"),
    (6010, "Payroll Tax Expense", "Expense", "Debit"),
    (6100, "Rent Expense", "Expense", "Debit"),
    (6200, "Utilities Expense", "Expense", "Debit"),
    (6300, "Insurance Expense", "Expense", "Debit"),
    (6400, "Repairs and Maintenance", "Expense", "Debit"),
    (6500, "Office Supplies", "Expense", "Debit"),
    (6600, "Consulting Fees", "Expense", "Debit"),
    (6700, "Travel and Entertainment", "Expense", "Debit"),
    (6800, "Depreciation Expense", "Expense", "Debit"),
    (6900, "Bad Debt Expense", "Expense", "Debit"),
    (6950, "Bank Fees", "Expense", "Debit"),
    (6990, "Miscellaneous Expense", "Expense", "Debit"),
    (7000, "Interest Expense", "Expense", "Debit"),
]
ALL_ACCTS = [a[0] for a in COA]

# (user_id, full_name, department, role, approval_limit, hire_date, termination_date)
# approval_limit = largest MANUAL entry this user may post without a second person approving it.
USERS = [
    ("SYS_BATCH", "System Batch Process", "IT", "System", None, "2018-01-01", None),
    ("dwhitfield", "Dana Whitfield", "Finance", "CFO", 1000000, "2016-04-11", None),
    ("mlee", "Marcus Lee", "Accounting", "Controller", 250000, "2019-02-04", None),
    ("pshah", "Priya Shah", "Accounting", "Assistant Controller", 100000, "2020-08-17", None),
    ("tbecker", "Tom Becker", "Accounting", "GL Accountant", 50000, "2021-06-01", None),
    ("agomez", "Alicia Gomez", "Accounting", "GL Accountant", 50000, "2022-01-10", None),
    ("koneil", "Kevin O'Neil", "Accounts Payable", "AP Clerk", 10000, "2021-03-15", None),
    ("skim", "Sara Kim", "Accounts Payable", "AP Clerk", 10000, "2023-05-22", None),
    ("jporter", "James Porter", "Accounts Payable", "AP Clerk", 10000, "2019-09-09", "2025-06-13"),
    ("lchu", "Linda Chu", "Accounts Receivable", "AR Clerk", 10000, "2020-11-02", None),
    ("rdouglas", "Ray Douglas", "Payroll", "Payroll Specialist", 25000, "2018-07-23", None),
    ("npatel", "Nina Patel", "Accounting", "Fixed Asset Accountant", 25000, "2022-09-12", None),
    ("ohaddad", "Omar Haddad", "Treasury", "Treasury Analyst", 50000, "2021-10-04", None),
    ("bcarter", "Ben Carter", "IT", "IT Administrator", 0, "2020-03-02", None),
]
USER_ROLE = {u[0]: u[3] for u in USERS}
USER_LIMIT = {u[0]: u[4] for u in USERS}

# Which accounts each role is allowed to post to (the company's access matrix)
ROLE_ACCESS = {
    "System": ALL_ACCTS,
    "CFO": ALL_ACCTS,
    "Controller": ALL_ACCTS,
    "Assistant Controller": ALL_ACCTS,
    "GL Accountant": ALL_ACCTS,
    "AP Clerk": [1000, 1200, 1300, 2000, 2100, 6200, 6400, 6500, 6600, 6700],
    "AR Clerk": [1000, 1100, 1150, 2300, 4000, 4100, 4900],
    "Payroll Specialist": [1010, 2110, 2200, 6000, 6010],
    "Fixed Asset Accountant": [1500, 1510, 2000, 2100, 6400, 6800],
    "Treasury Analyst": [1000, 1010, 2200, 2300, 2500, 6950, 7000],
    "IT Administrator": [],
}

# Who reviews whom (used to pick a realistic approver)
MANAGER = {
    "koneil": "pshah", "skim": "pshah", "jporter": "pshah", "lchu": "pshah",
    "rdouglas": "pshah", "npatel": "pshah", "ohaddad": "pshah",
    "tbecker": "pshah", "agomez": "pshah", "pshah": "mlee", "mlee": "dwhitfield",
    "dwhitfield": "mlee",
}

HOLIDAYS = [
    (date(2025, 1, 1), "New Year's Day"),
    (date(2025, 5, 26), "Memorial Day"),
    (date(2025, 7, 4), "Independence Day"),
    (date(2025, 9, 1), "Labor Day"),
    (date(2025, 11, 27), "Thanksgiving Day"),
    (date(2025, 11, 28), "Day after Thanksgiving"),
    (date(2025, 12, 25), "Christmas Day"),
    (date(2026, 1, 1), "New Year's Day"),
]
HOLIDAY_SET = {h[0] for h in HOLIDAYS}

CUSTOMERS = ["Midwest Retail", "Bluewater Hardware", "Crestline Builders", "Summit Home Center",
             "Granite State Supply", "Lakeshore Contractors", "Prairie Tool & Die", "Coastal Outfitters",
             "Redwood Industrial", "Northgate Distributors", "Valley Fasteners", "Pinecrest Mfg"]

# AP vendors: (name, account, mean_amount, sigma, invoices_per_month)
VENDORS = [
    ("Apex Industrial Supply", 1200, 30000, 0.45, 5),
    ("Northwind Components", 1200, 24000, 0.50, 4.5),
    ("Metro Power & Light", 6200, 6100, 0.15, 1),
    ("City Water Dept", 6200, 900, 0.20, 1),
    ("Harbor Properties LLC", 6100, None, 0, 1),   # fixed monthly rent
    ("Staples Business", 6500, 400, 0.60, 4),
    ("QuickFix Maintenance", 6400, 1800, 0.50, 2),
    ("Delta Travel", 6700, 1200, 0.70, 4),
    ("Summit Consulting Group", 6600, 7500, 0.30, 1),
    ("TechServe IT", 6600, 3000, 0.25, 1),
    ("Ironclad Equipment Co", 1500, 45000, 0.35, 0.34),
]

# ---------------------------------------------------------------------------
# 2. Helpers
# ---------------------------------------------------------------------------
def cents(x):
    """Dollars -> integer cents (avoids floating-point rounding errors)."""
    return int(round(x * 100))

def lognormal(mean, sigma):
    """Random positive amount with a long right tail, like real transaction amounts."""
    mu = math.log(mean) - sigma ** 2 / 2
    return random.lognormvariate(mu, sigma)

def is_business_day(d):
    return d.weekday() < 5 and d not in HOLIDAY_SET

def next_business_day(d, n=1):
    while n > 0:
        d += timedelta(days=1)
        if is_business_day(d):
            n -= 1
    return d

def at(d, start_hour, end_hour):
    """Random timestamp on day d between start_hour and end_hour."""
    seconds = random.randint(int(start_hour * 3600), int(end_hour * 3600) - 1)
    return datetime(d.year, d.month, d.day) + timedelta(seconds=seconds)

def month_end(year, month):
    nxt = date(year + (month == 12), month % 12 + 1, 1)
    return nxt - timedelta(days=1)

def days_in_fy():
    d = FY_START
    while d <= FY_END:
        yield d
        d += timedelta(days=1)

def pick_approver(preparer, amount_cents, force=None):
    """Manual entries over the preparer's limit need a different person with a high enough limit.
    Under the limit, approval is optional (about half get one anyway)."""
    if force is not None:
        return force or None
    limit = USER_LIMIT[preparer]
    if amount_cents <= cents(limit) and random.random() < 0.5:
        return None
    approver = MANAGER[preparer]
    while cents(USER_LIMIT[approver]) < amount_cents:
        approver = MANAGER[approver]
    return approver

ENTRIES = []      # every journal entry (list of dicts)
PLANTED = []      # (entry dict, anomaly_type, what was planted, tests expected to catch it)

def add_entry(posting_date, entry_ts, source, entered_by, description, lines, approved_by=None):
    """lines = list of (account_id, debit_cents, credit_cents). Returns the entry."""
    e = {
        "posting_date": posting_date, "entry_ts": entry_ts, "source": source,
        "entered_by": entered_by, "approved_by": approved_by,
        "description": description, "lines": lines,
    }
    ENTRIES.append(e)
    return e

def two_line(debit_acct, credit_acct, amt_cents):
    return [(debit_acct, amt_cents, 0), (credit_acct, 0, amt_cents)]

def manual(posting_date, entry_ts, user, description, dr, cr, amt_cents, approved_by="auto"):
    """Shortcut for a two-line manual entry. approved_by='auto' -> use pick_approver."""
    appr = pick_approver(user, amt_cents) if approved_by == "auto" else approved_by
    return add_entry(posting_date, entry_ts, "MANUAL", user, description,
                     two_line(dr, cr, amt_cents), appr)

def plant(entry, anomaly_type, detail, expected_tests):
    PLANTED.append((entry, anomaly_type, detail, expected_tests))
    return entry

# ---------------------------------------------------------------------------
# 3. Normal (legitimate) activity
# ---------------------------------------------------------------------------
invoice_no = 50000
sales_invoices = []

# 3a. Sales: nightly batch posts yesterday's invoices at ~2am (every day, incl. weekends - online orders)
for d in days_in_fy():
    n = random.randint(3, 7) if d.weekday() < 5 else random.randint(1, 3)
    for _ in range(n):
        invoice_no += 1
        cust = random.choice(CUSTOMERS)
        net = cents(lognormal(4000, 0.9))
        tax = int(round(net * 0.07))
        ts = at(d + timedelta(days=1), 2.0, 2.75)
        desc = f"Sales invoice INV-{invoice_no} {cust}"
        e = add_entry(d, ts, "AUTO", "SYS_BATCH", desc,
                      [(1100, net + tax, 0), (4000, 0, net), (2300, 0, tax)])
        sales_invoices.append((d, net + tax, cust, invoice_no, e))
        cogs = int(round(net * random.uniform(0.50, 0.58)))
        add_entry(d, ts, "AUTO", "SYS_BATCH", f"COGS relief INV-{invoice_no}", two_line(5000, 1200, cogs))

# 3b. Customer payments: bank lockbox file imported ~6am on business days, 25-50 days after invoice
for (inv_date, amt, cust, inv, _) in sales_invoices:
    if random.random() < 0.02:
        continue  # some invoices stay unpaid
    pay = inv_date + timedelta(days=random.randint(25, 50))
    while not is_business_day(pay):
        pay += timedelta(days=1)
    if pay > FY_END:
        continue
    add_entry(pay, at(pay, 6.0, 6.9), "AUTO", "SYS_BATCH",
              f"Customer payment - {cust} INV-{inv}", two_line(1000, 1100, amt))

# 3c. Vendor invoices (AP subledger interface) and payments (Thursday check run)
ap_invoices = []
for month in range(1, 13):
    for (vendor, acct, mean, sigma, per_month) in VENDORS:
        count = int(per_month) + (1 if random.random() < per_month % 1 else 0)
        for _ in range(count):
            d = date(2025, month, random.randint(1, 28))
            while not is_business_day(d):
                d += timedelta(days=1)
            amt = cents(15000) if mean is None else cents(lognormal(mean, sigma))
            ref = f"{vendor.split()[0][:3].upper()}-{random.randint(10000, 99999)}"
            desc = f"AP invoice - {vendor} #{ref}"
            e = add_entry(d, at(d, 9.0, 17.0), "AUTO", "SYS_BATCH", desc, two_line(acct, 2000, amt))
            ap_invoices.append((d, vendor, acct, amt, ref, e))
            pay = d + timedelta(days=30)
            while pay.weekday() != 3:  # next Thursday
                pay += timedelta(days=1)
            if pay in HOLIDAY_SET:
                pay = next_business_day(pay)
            if pay <= FY_END:
                add_entry(pay, at(pay, 15.0, 15.5), "AUTO", "SYS_BATCH",
                          f"AP payment - {vendor} #{ref}", two_line(2000, 1000, amt))

# 3d. Payroll every other Friday + treasury funds the payroll account the day before (rounded up)
payday = date(2025, 1, 10)
while payday <= FY_END:
    gross = cents(lognormal(49000, 0.05))
    er_tax = int(round(gross * 0.0765))
    withheld = int(round(gross * 0.22))
    net_pay = gross - withheld
    add_entry(payday, at(payday, 5.0, 5.5), "AUTO", "SYS_BATCH", f"Payroll run {payday:%m/%d/%Y}",
              [(6000, gross, 0), (6010, er_tax, 0), (1010, 0, net_pay), (2200, 0, withheld + er_tax)])
    fund_day = payday - timedelta(days=1)
    while not is_business_day(fund_day):
        fund_day -= timedelta(days=1)
    funding = int(math.ceil(net_pay / 100000.0)) * 100000  # rounded up to nearest $1,000
    manual(fund_day, at(fund_day, 9.0, 11.0), "ohaddad", f"Fund payroll account - {payday:%m/%d}",
           1010, 1000, funding, approved_by="pshah")
    if random.random() < 0.5:  # remit payroll taxes
        manual(fund_day, at(fund_day, 11.0, 15.0), "ohaddad", "Remit payroll taxes - EFTPS",
               2200, 1000, withheld + er_tax, approved_by="pshah")
    payday += timedelta(days=14)

# 3e. Month-end close entries
sales_tax_by_month = {}
for (d, amt, _, _, e) in sales_invoices:
    sales_tax_by_month[d.month] = sales_tax_by_month.get(d.month, 0) + e["lines"][2][2]

for month in range(1, 13):
    me = month_end(2025, month)
    # close happens on the first 1-5 business days after month end, keyed back to month end
    close_days = [next_business_day(me, k) for k in range(1, 6)]

    def close_ts(late=False):
        d = random.choice(close_days)
        return at(d, 8.0, 21.5 if late else 18.5)

    # Depreciation from fixed asset module
    add_entry(me, at(me + timedelta(days=1), 1.0, 1.5), "AUTO", "SYS_BATCH",
              f"Monthly depreciation {me:%b %Y}", two_line(6800, 1510, cents(20416.67)))
    # Prepaid insurance amortization (39,000 / 12)
    manual(me, close_ts(), "agomez", f"Amortize prepaid insurance {me:%b %Y}", 6300, 1300, cents(3250))
    # Utilities accrual (estimate, rounded to $100) + automatic reversal on day 1 of next month
    util = int(round(lognormal(6200, 0.1) / 100)) * 10000
    clerk = "koneil" if month % 2 else ("jporter" if month < 6 else "skim")
    manual(me, close_ts(), clerk, f"Accrue utilities {me:%b %Y}", 6200, 2100, util)
    rev_day = me + timedelta(days=1)
    if rev_day <= FY_END:
        add_entry(rev_day, at(rev_day, 1.5, 1.8), "AUTO", "SYS_BATCH",
                  f"Reversal - Accrue utilities {me:%b %Y}", two_line(2100, 6200, util))
    # Accrued payroll (days worked but not yet paid) + reversal
    accr = cents(lognormal(28000, 0.15))
    manual(me, close_ts(), "rdouglas", f"Accrue payroll {me:%b %Y}", 6000, 2110, accr)
    if rev_day <= FY_END:
        add_entry(rev_day, at(rev_day, 1.5, 1.8), "AUTO", "SYS_BATCH",
                  f"Reversal - Accrue payroll {me:%b %Y}", two_line(2110, 6000, accr))
    # Bank fees and loan interest from the bank statement
    manual(me, close_ts(), "ohaddad", f"Bank service charges {me:%b %Y}", 6950, 1000,
           cents(lognormal(380, 0.25)))
    manual(me, close_ts(), "ohaddad", f"Interest - term loan {me:%b %Y}", 7000, 1000, cents(5416.67))
    # Sales tax remittance for the month (paid ~20th of next month)
    pay = date(2025 + (month == 12), month % 12 + 1, 20)
    while not is_business_day(pay):
        pay += timedelta(days=1)
    if pay <= FY_END:
        manual(pay, at(pay, 9.0, 16.0), "ohaddad", f"Sales tax remittance {me:%b %Y}",
               2300, 1000, sales_tax_by_month[month], approved_by="pshah")
    # Quarterly items
    if month in (3, 6, 9, 12):
        manual(me, close_ts(late=True), "mlee", f"Q{month // 3} bonus accrual", 6000, 2110,
               cents(50000), approved_by="dwhitfield")
        manual(me, close_ts(), "tbecker", f"Q{month // 3} allowance for doubtful accounts", 6900, 1150,
               cents(lognormal(7500, 0.3)))
        manual(me, close_ts(), "pshah", f"Accrue Q{month // 3} audit and tax fees", 6600, 2100,
               cents(12500), approved_by="mlee")
    # Customer write-offs
    manual(me, close_ts(), "lchu", f"Write off uncollectible balances {me:%b %Y}", 1150, 1100,
           cents(lognormal(1400, 0.5)))

# Legitimate weekend close work: GL team came in on a Saturday during close
for sat, me in [(date(2025, 4, 5), date(2025, 3, 31)), (date(2025, 10, 4), date(2025, 9, 30)),
                (date(2026, 1, 3), date(2025, 12, 31))]:
    for user in ("tbecker", "agomez"):
        a, b = random.sample([6200, 6400, 6500, 6700, 6990], 2)
        manual(me, at(sat, 9.0, 14.0), user, f"Reclass {me:%b} expense coding - per review",
               a, b, cents(lognormal(1800, 0.6)))

# 3f. Day-to-day manual entries during the month
RECLASS_REASONS = ["miscoded vendor invoice", "coding correction", "per department review",
                   "per budget owner", "wrong cost center"]
VAGUE_BUT_LEGIT = ["true-up", "reclass", "per ML", "cleanup", "adjust per recon"]
for d in days_in_fy():
    if not is_business_day(d):
        continue
    # GL accountants: reclasses between expense accounts
    for user in ("tbecker", "agomez"):
        if random.random() < 0.35:
            a, b = random.sample([6200, 6400, 6500, 6600, 6700, 6990], 2)
            desc = (random.choice(VAGUE_BUT_LEGIT) if random.random() < 0.05
                    else f"Reclass {random.choice(RECLASS_REASONS)}")
            manual(d, at(d, 8.0, 18.0), user, desc, a, b, cents(lognormal(1500, 0.8)))
    # AP clerks: accrue invoices not yet received
    for user in ("koneil", "skim", "jporter"):
        if user == "jporter" and d > date(2025, 6, 13):
            continue
        if user == "skim" and d < date(2025, 6, 16):
            continue  # Sara took over James's workload after he left
        if random.random() < 0.15:
            v = random.choice([v for v in VENDORS if v[1] in (6400, 6500, 6600, 6700) and v[2]])
            amt = cents(lognormal(v[2], 0.9))
            manual(d, at(d, 8.0, 17.5), user, f"Accrue unbilled - {v[0]}", v[1], 2100, amt)
    # AR clerk: customer credit memos
    if random.random() < 0.15:
        cust = random.choice(CUSTOMERS)
        manual(d, at(d, 8.0, 17.0), "lchu", f"Credit memo - {cust} pricing dispute", 4900, 1100,
               cents(lognormal(700, 0.7)))
    # Fixed assets: small repairs accrual
    if random.random() < 0.04:
        manual(d, at(d, 9.0, 17.0), "npatel", "Accrue equipment repair - forklift service", 6400, 2100,
               cents(lognormal(2200, 0.5)))

# ---------------------------------------------------------------------------
# 4. Planted anomalies - kept in data/answer_key/ so you can't see them by accident.
#    exec() runs that file as if its code were pasted right here.
# ---------------------------------------------------------------------------
exec((KEY / "plant_anomalies.py").read_text())

# ---------------------------------------------------------------------------
# 5. Assign JE numbers in the order entries were keyed (like a real ERP)
# ---------------------------------------------------------------------------
ENTRIES.sort(key=lambda e: e["entry_ts"])
for i, e in enumerate(ENTRIES, start=100001):
    e["je_id"] = i

# ---------------------------------------------------------------------------
# 6. Trial balance from the COMPLETE ledger (before the extract problems)
# ---------------------------------------------------------------------------
OPENING = {1000: 1200000, 1010: 50000, 1100: 850000, 1150: -40000, 1200: 600000, 1300: 39000,
           1500: 2400000, 1510: -900000, 2000: -420000, 2100: -85000, 2110: -60000,
           2200: -25000, 2300: -30000, 2500: -1000000, 3000: -500000}
OPENING[3100] = -sum(OPENING.values())  # retained earnings plugs so opening TB balances
activity = {a: 0 for a in ALL_ACCTS}
for e in ENTRIES:
    for (acct, dr, cr) in e["lines"]:
        activity[acct] += dr - cr

# ---------------------------------------------------------------------------
# 7. Write files
# ---------------------------------------------------------------------------
def write_csv(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)

write_csv(RAW / "chart_of_accounts.csv", ["account_id", "account_name", "account_type", "normal_balance"], COA)
write_csv(RAW / "users.csv", ["user_id", "full_name", "department", "role", "approval_limit",
                              "hire_date", "termination_date"], USERS)
write_csv(RAW / "role_account_access.csv", ["role", "account_id"],
          [(role, a) for role, accts in ROLE_ACCESS.items() for a in accts])
write_csv(RAW / "holidays.csv", ["holiday_date", "holiday_name"], HOLIDAYS)
write_csv(RAW / "trial_balance.csv", ["account_id", "opening_balance", "ending_balance"],
          [(a, f"{OPENING.get(a, 0):.2f}",
            f"{(OPENING.get(a, 0) * 100 + activity[a]) / 100:.2f}") for a in ALL_ACCTS])

gl_rows = []
for e in ENTRIES:
    if e is dropped_entry:
        continue
    lines = e["lines"][:2] if e is dropped_line_entry else e["lines"]
    for n, (acct, dr, cr) in enumerate(lines, start=1):
        gl_rows.append((e["je_id"], n, e["posting_date"].isoformat(),
                        e["entry_ts"].strftime("%Y-%m-%d %H:%M:%S"), acct,
                        f"{dr / 100:.2f}", f"{cr / 100:.2f}", e["description"], e["source"],
                        e["entered_by"], e["approved_by"] or ""))
write_csv(RAW / "gl_lines.csv", ["je_id", "line_no", "posting_date", "entry_timestamp", "account_id",
                                 "debit", "credit", "description", "source", "entered_by", "approved_by"],
          gl_rows)

write_csv(KEY / "answer_key.csv", ["anomaly_no", "je_id", "anomaly_type", "what_was_planted",
                                   "tests_expected_to_catch"],
          [(n, e["je_id"], t, detail, tests)
           for n, (e, t, detail, tests) in enumerate(sorted(PLANTED, key=lambda p: p[0]["je_id"]), start=1)])

print(f"Journal entries: {len(ENTRIES) - 1:,}   GL lines: {len(gl_rows):,}")
print("Answer key written to data/answer_key/ - don't open it until Phase 5.")
