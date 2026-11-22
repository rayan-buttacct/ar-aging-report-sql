"""SPOILER: this file plants the anomalies. Do not open until Phase 5.
It is run by scripts/generate_data.py and uses that script's helpers."""

# ---------------------------------------------------------------------------
# 4. Planted anomalies  (answer key)
# ---------------------------------------------------------------------------
D = date
T = datetime
C = cents

# Weekend / holiday postings
plant(manual(D(2025, 3, 16), T(2025, 3, 16, 14, 22), "tbecker", "Expense reimbursement - conference",
             6990, 1000, C(4817.33), approved_by="pshah"),
      "weekend_posting", "Manual entry posted and keyed on a Sunday", "T01")
plant(manual(D(2025, 7, 4), T(2025, 7, 4, 11, 40), "mlee", "Service revenue - Q3 consulting engagement",
             1100, 4100, C(18437.60), approved_by=None),
      "holiday_posting", "Controller books manual revenue on July 4th, no approver", "T01,T11")
plant(manual(D(2025, 11, 27), T(2025, 11, 27, 16, 10), "ohaddad", "Loan payment",
             2500, 1000, C(7312.45), approved_by=None),
      "holiday_posting", "Cash out on Thanksgiving Day", "T01")

# Round dollar amounts
plant(manual(D(2025, 4, 22), T(2025, 4, 22, 10, 31), "pshah", "Accrue consulting fees - strategic review",
             6600, 2100, C(75000), approved_by="mlee"),
      "round_amount", "Large round-dollar accrual with thin support", "T02")
plant(manual(D(2025, 9, 10), T(2025, 9, 10, 13, 45), "tbecker", "Transfer to suspense pending review",
             1900, 1000, C(120000), approved_by="mlee"),
      "round_amount", "Round $120,000 cash moved into suspense", "T02,T11,T13")
plant(manual(D(2025, 6, 18), T(2025, 6, 18, 15, 2), "agomez", "Accrual - estimated",
             6990, 2100, C(40000), approved_by=None),
      "round_amount", "Round $40,000 'estimated' accrual to misc expense", "T02,T12,T13")

# Just under approval limits
plant(manual(D(2025, 2, 12), T(2025, 2, 12, 10, 18), "koneil", "Professional services - J. Moreno",
             6600, 1000, C(9975), approved_by=None),
      "just_under_limit", "$9,975 vs $10,000 limit, paid straight from cash", "T03,T02")
plant(manual(D(2025, 10, 15), T(2025, 10, 15, 14, 51), "koneil", "Office equipment purchase",
             6500, 1000, C(9948.12), approved_by=None),
      "just_under_limit", "$9,948.12 vs $10,000 limit", "T03")
plant(manual(D(2025, 8, 20), T(2025, 8, 20, 11, 27), "tbecker", "Accrue travel - sales conference",
             6700, 2100, C(49850), approved_by=None),
      "just_under_limit", "$49,850 vs $50,000 limit", "T03,T13")
for hh, mm, amt in [(10, 2, 9800), (10, 9, 9750)]:
    plant(manual(D(2025, 11, 5), T(2025, 11, 5, hh, mm), "skim", "QuickFix Maintenance - dock repair",
                 6400, 2000, C(amt), approved_by=None),
          "split_entry", "One $19,550 invoice split into two entries minutes apart to stay under $10,000",
          "T03,T10")

# Users posting outside their role
plant(manual(D(2025, 9, 23), T(2025, 9, 23, 11, 15), "bcarter", "Software license reimbursement",
             6600, 1000, C(3480), approved_by=None),
      "outside_role", "IT administrator (no posting rights) posts a cash disbursement", "T04")
plant(manual(D(2025, 7, 23), T(2025, 7, 23, 13, 33), "lchu", "Payroll correction",
             6000, 1000, C(2615.80), approved_by=None),
      "outside_role", "AR clerk posts to salaries expense", "T04")
plant(manual(D(2025, 5, 14), T(2025, 5, 14, 15, 48), "koneil", "Customer credit memo",
             4900, 1100, C(4210), approved_by=None),
      "outside_role", "AP clerk issues a customer credit (could hide stolen customer payments)", "T04")

# Terminated user still posting
plant(manual(D(2025, 7, 2), T(2025, 7, 2, 9, 12), "jporter", "Vendor payment - manual check",
             6600, 1000, C(6840), approved_by=None),
      "terminated_user", "Posted 19 days after termination", "T05")
plant(manual(D(2025, 8, 14), T(2025, 8, 14, 14, 3), "jporter", "Supplies reimbursement",
             6500, 1000, C(3115.27), approved_by=None),
      "terminated_user", "Posted two months after termination", "T05")

# Self-approved / unapproved over limit
plant(manual(D(2025, 3, 28), T(2025, 3, 28, 16, 40), "pshah", "Consulting accrual",
             6600, 2100, C(62410.55), approved_by="pshah"),
      "self_approved", "Assistant controller approved own entry", "T06")
plant(manual(D(2025, 10, 31), T(2025, 10, 31, 17, 5), "tbecker", "Insurance true-up",
             6300, 1300, C(18904.12), approved_by="tbecker"),
      "self_approved", "GL accountant approved own entry at month end", "T06,T07")
plant(manual(D(2025, 12, 31), T(2025, 12, 31, 18, 22), "mlee", "Release excess accrual",
             2100, 6600, C(210000), approved_by="mlee"),
      "self_approved", "Controller self-approves $210k accrual release on Dec 31 (cookie-jar reserve)",
      "T06,T07,T02,T11,T13")
plant(manual(D(2025, 4, 9), T(2025, 4, 9, 13, 20), "koneil", "Consulting services",
             6600, 1000, C(14620.33), approved_by=None),
      "unapproved_over_limit", "$14,620 by AP clerk (limit $10,000), no approver", "T06")
plant(manual(D(2025, 9, 17), T(2025, 9, 17, 10, 44), "npatel", "Equipment purchase - forklift",
             1500, 1000, C(38775), approved_by=None),
      "unapproved_over_limit", "$38,775 by FA accountant (limit $25,000), no approver; FA role has no cash access",
      "T06,T04")

# Period-end manual entries
plant(manual(D(2025, 12, 31), T(2025, 12, 31, 17, 48), "mlee", "Revenue - Q4 shipment Midwest Retail",
             1100, 4000, C(186342.18), approved_by="dwhitfield"),
      "period_end_manual", "Large manual revenue on last day of year, bypasses billing system", "T07,T11,T13")
plant(manual(D(2025, 12, 30), T(2025, 12, 30, 16, 20), "pshah", "Service revenue - year-end billing",
             1100, 4100, C(94118.40), approved_by="mlee"),
      "period_end_manual", "Manual service revenue Dec 30", "T07,T11")
plant(manual(D(2025, 6, 30), T(2025, 6, 30, 18, 55), "agomez", "Inventory adjustment - cycle count",
             1200, 5000, C(77560.90), approved_by="mlee"),
      "period_end_manual", "Quarter-end credit to COGS boosts gross margin", "T07,T11,T13")

# Backdated entries (keyed long after period close)
plant(manual(D(2025, 12, 31), T(2026, 1, 27, 10, 14), "mlee", "Late billing - December",
             1100, 4000, C(68904.33), approved_by="dwhitfield"),
      "backdated", "Keyed Jan 27, 2026 into FY2025 (27 days after year end)", "T08,T07,T11")
plant(manual(D(2025, 12, 31), T(2026, 2, 4, 15, 30), "dwhitfield", "Bonus accrual reversal",
             2110, 6000, C(55318), approved_by="mlee"),
      "backdated", "CFO keys expense reduction into FY2025 on Feb 4, 2026", "T08,T07")
plant(manual(D(2025, 5, 31), T(2025, 7, 15, 11, 2), "tbecker", "Reclass rent to prepaid",
             1300, 6100, C(12480.66), approved_by="pshah"),
      "backdated", "Keyed July 15 into May (45 days late); defers rent expense", "T08,T11")

# Odd hours
plant(manual(D(2025, 8, 26), T(2025, 8, 26, 2, 47), "agomez", "Petty cash replenishment",
             6990, 1000, C(5612.08), approved_by=None),
      "odd_hours", "Human user posting at 2:47 AM", "T09")
plant(manual(D(2025, 11, 12), T(2025, 11, 12, 3, 21), "ohaddad", "Wire fee",
             6950, 1000, C(8940.17), approved_by=None),
      "odd_hours", "3:21 AM 'wire fee' ~20x normal bank fees", "T09,T13")

# Duplicates of real vendor invoices (one with a slightly altered invoice number)
candidates = [i for i in ap_invoices if i[2] in (6400, 6600, 6700) and i[0] < D(2025, 12, 1)]
for k, (d, vendor, acct, amt, ref, _) in enumerate(random.sample(candidates, 3)):
    d2 = next_business_day(d, random.randint(1, 4))
    ref2 = ref + "-1" if k == 2 else ref
    e = add_entry(d2, at(d2, 9.0, 17.0), "AUTO", "SYS_BATCH", f"AP invoice - {vendor} #{ref2}",
                  two_line(acct, 2000, amt))
    plant(e, "duplicate", f"Duplicate of {vendor} invoice #{ref} ({'altered ref' if k == 2 else 'exact copy'})",
          "T10")

# Unusual account pairings
plant(manual(D(2025, 11, 20), T(2025, 11, 20, 14, 8), "npatel", "Capitalize maintenance costs",
             1500, 6400, C(33410.72), approved_by="pshah"),
      "unusual_pairing", "Dr Equipment / Cr Repairs: expenses turned into assets", "T11")
plant(manual(D(2025, 9, 5), T(2025, 9, 5, 12, 37), "lchu", "Cash sale",
             1000, 4000, C(7215), approved_by=None),
      "unusual_pairing", "Manual Dr Cash / Cr Revenue (revenue normally flows through AR)", "T11")
plant(manual(D(2025, 10, 8), T(2025, 10, 8, 16, 55), "agomez", "Prior period correction",
             3100, 6990, C(24618.39), approved_by=None),
      "unusual_pairing", "Dr Retained Earnings / Cr Expense: hides current expense in equity", "T11")

# Vague / missing descriptions
plant(manual(D(2025, 2, 26), T(2025, 2, 26, 11, 6), "tbecker", "misc",
             6990, 2100, C(3804.55), approved_by=None),
      "vague_description", "Description 'misc'", "T12")
plant(manual(D(2025, 6, 4), T(2025, 6, 4, 9, 58), "skim", "",
             6500, 2000, C(1947.20), approved_by=None),
      "vague_description", "Blank description", "T12")
plant(manual(D(2025, 9, 30), T(2025, 9, 30, 17, 36), "pshah", "adj",
             1900, 1100, C(16233.08), approved_by=None),
      "vague_description", "'adj' moving receivables into suspense at quarter end", "T12,T07,T11")

# Outliers (extra zero)
plant(manual(D(2025, 3, 12), T(2025, 3, 12, 10, 40), "skim", "Utilities - Metro Power & Light",
             6200, 2000, C(61240), approved_by="pshah"),
      "outlier_amount", "~10x normal monthly utility bill (extra zero); was approved", "T13")
plant(manual(D(2025, 7, 18), T(2025, 7, 18, 15, 12), "tbecker", "Staples Business - order 88213",
             6500, 2000, C(4187.50), approved_by=None),
      "outlier_amount", "~10x normal office supplies order", "T13")

# Fabricated amounts (Benford: one user's amounts cluster in leading digits 8-9)
for (m, dd, amt) in [(4, 3, 8712.40), (6, 11, 9184.66), (8, 7, 8905.13)]:
    plant(manual(D(2025, m, dd), at(D(2025, m, dd), 10.0, 16.0), "ohaddad", "Wire - advisory services",
                 6600, 1000, C(amt), approved_by=None),
          "fabricated_amount", "Treasury analyst wires to 'advisory services' (8xxx/9xxx amounts, outside role)",
          "T14,T04")

# Stealth: fake vendor through normal-looking entries (no test on the list is designed for this)
for (m, dd, amt, appr) in [(5, 20, 6284.19, None), (8, 12, 7031.55, "pshah"), (10, 22, 6618.02, None)]:
    plant(manual(D(2025, m, dd), at(D(2025, m, dd), 10.0, 15.0), "koneil",
                 f"Brightline Advisory - inv BA-{1040 + m}", 6600, 2000, C(amt), approved_by=appr),
          "fictitious_vendor", "Fake vendor billed via manual entry; vendor not in AP history",
          "none on list (vendor master analysis)")

# Extract integrity problems (found by the completeness check, T00)
dropped_line_entry = random.choice([s[4] for s in sales_invoices if s[0].month == 8])
plant(dropped_line_entry, "extract_dropped_line", "Sales tax line missing from extract -> entry out of balance",
      "T00")
dropped_entry = random.choice([e for e in ENTRIES if e["source"] == "MANUAL"
                               and e["description"].startswith("Reclass")
                               and e["posting_date"].month == 4])
plant(dropped_entry, "extract_missing_entry", "Entire entry missing from extract (je_id gap; TB won't tie)",
      "T00")

