import random
import psycopg2
from datetime import date, timedelta

random.seed(42)

conn = psycopg2.connect(dbname="mph_outcomes", user="omara-rahman",
                        host="localhost", port=5432)
cur = conn.cursor()

# ── Constants ──────────────────────────────────────────────────────────────────

CONCENTRATIONS = [
    "Epidemiology", "Biostatistics", "Health Policy", "Global Health",
    "Environmental Health", "Community Health", "Health Management",
    "Social & Behavioral Health",
]

TIERS = ["T10", "T11-25", "T26-50", "Unranked"]

GPA_RANGES = ["3.7-4.0", "3.3-3.6", "3.0-3.2", "Below 3.0"]

# GPA distribution skews higher at better-ranked schools
GPA_WEIGHTS = {
    "T10":      [0.45, 0.38, 0.14, 0.03],
    "T11-25":   [0.32, 0.40, 0.22, 0.06],
    "T26-50":   [0.22, 0.38, 0.28, 0.12],
    "Unranked": [0.14, 0.32, 0.32, 0.22],
}

# Tier distribution of the 500 graduates
TIER_WEIGHTS = [0.18, 0.30, 0.32, 0.20]   # T10, T11-25, T26-50, Unranked

# States associated with each tier (where schools are located)
TIER_STATES = {
    "T10":      ["Massachusetts", "Maryland", "New York", "North Carolina",
                 "California", "Georgia", "Pennsylvania", "Minnesota", "Michigan"],
    "T11-25":   ["Illinois", "Texas", "Washington", "Ohio", "Florida",
                 "Colorado", "Connecticut", "Missouri", "Arizona"],
    "T26-50":   ["Virginia", "Indiana", "Kentucky", "Tennessee", "Oregon",
                 "Wisconsin", "Iowa", "Louisiana", "Alabama", "South Carolina"],
    "Unranked": ["Mississippi", "Arkansas", "West Virginia", "Montana",
                 "Idaho", "Wyoming", "New Mexico", "Nevada", "Utah",
                 "Nebraska", "Kansas", "Oklahoma"],
}

GRADUATION_YEARS = [2019, 2020, 2021, 2022, 2023, 2024]
# Gradual growth in MPH enrollment + recent-year surge
YEAR_WEIGHTS    = [0.14, 0.15, 0.17, 0.18, 0.19, 0.17]

# practicum/internship rates by tier
PRACTICUM_RATE = {"T10": 0.90, "T11-25": 0.82, "T26-50": 0.72, "Unranked": 0.60}
INTERNSHIP_RATE= {"T10": 0.80, "T11-25": 0.68, "T26-50": 0.55, "Unranked": 0.42}

# ── Employer type weights by (tier, gpa_range) ───────────────────────────────
# Columns: Federal, State/Local Gov, Nonprofit, Academic, Private, Still Searching

EMPLOYER_WEIGHTS = {
    ("T10",      "3.7-4.0"): [0.22, 0.12, 0.15, 0.22, 0.22, 0.07],
    ("T10",      "3.3-3.6"): [0.18, 0.15, 0.18, 0.18, 0.22, 0.09],
    ("T10",      "3.0-3.2"): [0.14, 0.18, 0.22, 0.14, 0.20, 0.12],
    ("T10",      "Below 3.0"):[0.10, 0.18, 0.25, 0.10, 0.20, 0.17],
    ("T11-25",   "3.7-4.0"): [0.18, 0.15, 0.18, 0.18, 0.20, 0.11],
    ("T11-25",   "3.3-3.6"): [0.15, 0.18, 0.22, 0.14, 0.18, 0.13],
    ("T11-25",   "3.0-3.2"): [0.12, 0.20, 0.25, 0.10, 0.16, 0.17],
    ("T11-25",   "Below 3.0"):[0.08, 0.20, 0.28, 0.08, 0.14, 0.22],
    ("T26-50",   "3.7-4.0"): [0.14, 0.18, 0.22, 0.14, 0.18, 0.14],
    ("T26-50",   "3.3-3.6"): [0.10, 0.22, 0.26, 0.10, 0.14, 0.18],
    ("T26-50",   "3.0-3.2"): [0.08, 0.22, 0.28, 0.08, 0.12, 0.22],
    ("T26-50",   "Below 3.0"):[0.05, 0.22, 0.28, 0.05, 0.10, 0.30],
    ("Unranked", "3.7-4.0"): [0.10, 0.22, 0.26, 0.10, 0.14, 0.18],
    ("Unranked", "3.3-3.6"): [0.07, 0.24, 0.28, 0.08, 0.10, 0.23],
    ("Unranked", "3.0-3.2"): [0.05, 0.24, 0.30, 0.05, 0.08, 0.28],
    ("Unranked", "Below 3.0"):[0.04, 0.22, 0.30, 0.04, 0.06, 0.34],
}
EMPLOYER_TYPES = ["Federal", "State/Local Gov", "Nonprofit", "Academic", "Private", "Still Searching"]

# ── Job titles ────────────────────────────────────────────────────────────────
TITLES = {
    "Federal": {
        "Epidemiology":           ["Epidemiologist I", "Epidemiologist II", "Surveillance Epidemiologist", "Field Epidemiologist", "Applied Epidemiologist"],
        "Biostatistics":          ["Biostatistician I", "Mathematical Statistician", "Data Analyst", "Statistical Analyst"],
        "Health Policy":          ["Health Policy Analyst", "Program Analyst", "Health Economist", "Legislative Health Analyst"],
        "Global Health":          ["Global Health Advisor", "International Health Program Officer", "PEPFAR Coordinator"],
        "Environmental Health":   ["Environmental Health Scientist", "Environmental Health Specialist", "Toxicologist"],
        "Community Health":       ["Community Health Educator", "Public Health Advisor", "Health Program Specialist"],
        "Health Management":      ["Health Program Manager", "Health Administrator", "Management Analyst"],
        "Social & Behavioral Health": ["Behavioral Health Specialist", "Public Health Analyst", "Prevention Program Officer"],
    },
    "State/Local Gov": {
        "Epidemiology":           ["Epidemiologist", "Disease Surveillance Analyst", "Infectious Disease Specialist", "Chronic Disease Analyst"],
        "Biostatistics":          ["Public Health Data Analyst", "Biostatistician", "Research Analyst"],
        "Health Policy":          ["Health Policy Analyst", "Medicaid Policy Analyst", "Health Systems Analyst"],
        "Global Health":          ["Refugee Health Coordinator", "Global Health Program Specialist"],
        "Environmental Health":   ["Environmental Health Specialist", "Air Quality Specialist", "Environmental Health Inspector"],
        "Community Health":       ["Community Health Worker Supervisor", "Health Educator", "SNAP-Ed Coordinator", "Chronic Disease Prevention Specialist"],
        "Health Management":      ["Public Health Program Manager", "Health Department Administrator", "Planning Manager"],
        "Social & Behavioral Health": ["Substance Use Prevention Specialist", "Mental Health Program Coordinator", "Violence Prevention Specialist"],
    },
    "Nonprofit": {
        "Epidemiology":           ["Research Associate", "Data Analyst", "Epidemiologist"],
        "Biostatistics":          ["Research Analyst", "Data Scientist", "Biostatistician"],
        "Health Policy":          ["Policy Research Associate", "Health Equity Analyst", "Advocacy Associate"],
        "Global Health":          ["Program Officer", "Country Health Coordinator", "Global Health Fellow"],
        "Environmental Health":   ["Environmental Justice Coordinator", "Climate & Health Program Officer"],
        "Community Health":       ["Community Health Educator", "Outreach Coordinator", "Health Program Coordinator"],
        "Health Management":      ["Program Manager", "Operations Manager", "Development Associate"],
        "Social & Behavioral Health": ["Behavioral Health Coordinator", "Prevention Program Manager", "Health Communication Specialist"],
    },
    "Academic": {
        "Epidemiology":           ["Research Associate", "Postdoctoral Fellow", "Epidemiology Research Analyst", "Data Coordinator"],
        "Biostatistics":          ["Statistical Analyst", "Biostatistics Research Associate", "Postdoctoral Fellow"],
        "Health Policy":          ["Health Policy Research Associate", "Research Fellow", "Policy Analyst"],
        "Global Health":          ["Global Health Research Associate", "Research Coordinator", "Postdoctoral Researcher"],
        "Environmental Health":   ["Environmental Health Research Analyst", "Research Scientist", "Lab Coordinator"],
        "Community Health":       ["Community Health Research Associate", "Program Evaluator", "Research Coordinator"],
        "Health Management":      ["Health Systems Research Associate", "Administrative Research Analyst"],
        "Social & Behavioral Health": ["Research Associate", "Survey Research Analyst", "Behavioral Health Research Fellow"],
    },
    "Private": {
        "Epidemiology":           ["Epidemiologist", "Health Data Scientist", "Pharmacovigilance Analyst", "Real World Evidence Analyst", "Clinical Research Associate"],
        "Biostatistics":          ["Biostatistician", "Senior Data Analyst", "Statistical Programmer", "Health Data Scientist", "Quantitative Analyst"],
        "Health Policy":          ["Health Policy Consultant", "Management Consultant", "Health Economics Analyst", "HEOR Analyst"],
        "Global Health":          ["Global Health Consultant", "International Development Analyst", "Healthcare Strategy Associate"],
        "Environmental Health":   ["Environmental Consultant", "EHS Specialist", "Industrial Hygienist"],
        "Community Health":       ["Health Education Specialist", "Wellness Consultant", "Public Health Consultant"],
        "Health Management":      ["Healthcare Consultant", "Strategy Associate", "Operations Analyst", "Project Manager"],
        "Social & Behavioral Health": ["Behavioral Health Consultant", "Health Communication Strategist", "Social Impact Analyst"],
    },
    "Still Searching": {
        c: ["Seeking Employment"] for c in ["Epidemiology","Biostatistics","Health Policy","Global Health","Environmental Health","Community Health","Health Management","Social & Behavioral Health"]
    },
}

# ── Salary ranges by (employer_type, tier) ───────────────────────────────────
SALARY_RANGES = {
    ("Federal",         "T10"):      (68000, 98000),
    ("Federal",         "T11-25"):   (62000, 90000),
    ("Federal",         "T26-50"):   (58000, 84000),
    ("Federal",         "Unranked"): (54000, 78000),
    ("State/Local Gov", "T10"):      (55000, 80000),
    ("State/Local Gov", "T11-25"):   (50000, 74000),
    ("State/Local Gov", "T26-50"):   (46000, 68000),
    ("State/Local Gov", "Unranked"): (42000, 62000),
    ("Nonprofit",       "T10"):      (52000, 78000),
    ("Nonprofit",       "T11-25"):   (46000, 70000),
    ("Nonprofit",       "T26-50"):   (42000, 64000),
    ("Nonprofit",       "Unranked"): (38000, 58000),
    ("Academic",        "T10"):      (55000, 85000),
    ("Academic",        "T11-25"):   (50000, 76000),
    ("Academic",        "T26-50"):   (45000, 68000),
    ("Academic",        "Unranked"): (40000, 62000),
    ("Private",         "T10"):      (82000, 145000),
    ("Private",         "T11-25"):   (72000, 125000),
    ("Private",         "T26-50"):   (62000, 108000),
    ("Private",         "Unranked"): (55000, 90000),
}

# Biostatistics premium: multiply salary bounds by this factor
BIOSTATS_PREMIUM = 1.10

# ── Remote option weights by employer type ────────────────────────────────────
REMOTE_WEIGHTS = {
    "Federal":         [0.08, 0.50, 0.42],
    "State/Local Gov": [0.04, 0.30, 0.66],
    "Nonprofit":       [0.22, 0.46, 0.32],
    "Academic":        [0.10, 0.40, 0.50],
    "Private":         [0.32, 0.45, 0.23],
    "Still Searching": [0.00, 0.00, 1.00],
}
REMOTE_OPTIONS = ["Remote", "Hybrid", "On-site"]

# ── Concentration match weights by employer_type ──────────────────────────────
MATCH_WEIGHTS = {
    "Federal":         [0.55, 0.35, 0.10],
    "State/Local Gov": [0.50, 0.38, 0.12],
    "Nonprofit":       [0.40, 0.42, 0.18],
    "Academic":        [0.58, 0.32, 0.10],
    "Private":         [0.35, 0.42, 0.23],
    "Still Searching": [0.00, 0.00, 1.00],
}
MATCH_OPTIONS = ["Direct Match", "Related", "Unrelated"]

# ── Loan debt by tier and state (private vs public school proxy) ──────────────
# T10 schools are mostly private → higher debt
DEBT_RANGES = {
    "T10":      (55000, 130000),
    "T11-25":   (35000, 95000),
    "T26-50":   (20000, 70000),
    "Unranked": (12000, 55000),
}

# ── Helpers ───────────────────────────────────────────────────────────────────
def weighted_choice(options, weights):
    r = random.random() * sum(weights)
    cumulative = 0
    for o, w in zip(options, weights):
        cumulative += w
        if r <= cumulative:
            return o
    return options[-1]

def time_to_employment(tier, gpa, had_practicum, had_internship, grad_year):
    """Return days-to-employment, or None if still searching."""
    base = {
        "T10":      random.randint(25, 90),
        "T11-25":   random.randint(40, 120),
        "T26-50":   random.randint(60, 160),
        "Unranked": random.randint(80, 200),
    }[tier]

    # GPA bonus
    gpa_adj = {"3.7-4.0": -15, "3.3-3.6": -5, "3.0-3.2": 5, "Below 3.0": 18}[gpa]

    # Experience bonus
    exp_adj = 0
    if had_practicum:
        exp_adj -= random.randint(8, 20)
    if had_internship:
        exp_adj -= random.randint(12, 30)

    # Recent-grad market penalty (2023 and 2024)
    year_adj = 0
    if grad_year == 2023:
        year_adj = random.randint(15, 40)
    elif grad_year == 2024:
        year_adj = random.randint(25, 60)

    return max(7, base + gpa_adj + exp_adj + year_adj)

# ── Generate 500 graduates ────────────────────────────────────────────────────
grad_rows = []
employment_rows = []
debt_rows = []

for _ in range(500):
    tier = weighted_choice(TIERS, TIER_WEIGHTS)
    gpa  = weighted_choice(GPA_RANGES, GPA_WEIGHTS[tier])
    conc = random.choice(CONCENTRATIONS)
    year = weighted_choice(GRADUATION_YEARS, YEAR_WEIGHTS)
    state = random.choice(TIER_STATES[tier])

    had_practicum  = 1 if random.random() < PRACTICUM_RATE[tier] else 0
    had_internship = 1 if random.random() < INTERNSHIP_RATE[tier] else 0

    grad_rows.append((year, conc, tier, gpa, state, had_practicum, had_internship))

cur.executemany(
    """INSERT INTO graduates
       (graduation_year, concentration, school_tier, gpa_range, state_of_school,
        had_practicum, had_internship)
       VALUES (%s,%s,%s,%s,%s,%s,%s)""",
    grad_rows
)
conn.commit()

cur.execute("""SELECT graduate_id, school_tier, gpa_range, concentration,
                      had_practicum, had_internship, graduation_year
               FROM graduates ORDER BY graduate_id""")
grads = cur.fetchall()

for grad_id, tier, gpa, conc, practicum, internship, grad_year in grads:
    # ── Employment ──────────────────────────────────────────────────────────
    emp_weights = EMPLOYER_WEIGHTS[(tier, gpa)]
    emp_type    = weighted_choice(EMPLOYER_TYPES, emp_weights)

    title = random.choice(TITLES[emp_type][conc])

    # Concentration match
    match = weighted_choice(MATCH_OPTIONS, MATCH_WEIGHTS[emp_type])

    # Remote
    remote = weighted_choice(REMOTE_OPTIONS, REMOTE_WEIGHTS[emp_type])

    if emp_type == "Still Searching":
        days   = None
        salary = None
    else:
        days = time_to_employment(tier, gpa, practicum, internship, grad_year)

        lo, hi = SALARY_RANGES[(emp_type, tier)]
        if conc == "Biostatistics":
            lo = int(lo * BIOSTATS_PREMIUM)
            hi = int(hi * BIOSTATS_PREMIUM)
        # GPA nudge on salary
        gpa_salary_adj = {"3.7-4.0": 1.06, "3.3-3.6": 1.02, "3.0-3.2": 0.98, "Below 3.0": 0.94}[gpa]
        lo = int(lo * gpa_salary_adj)
        hi = int(hi * gpa_salary_adj)
        salary = round(random.randint(lo, hi) / 1000) * 1000

    employment_rows.append((grad_id, emp_type, title, match, days, salary, remote))

    # ── Loan debt ────────────────────────────────────────────────────────────
    debt_lo, debt_hi = DEBT_RANGES[tier]
    total_debt = round(random.randint(debt_lo, debt_hi) / 1000) * 1000

    # Monthly payment: roughly 1% of total debt (10-yr standard)
    monthly = round(total_debt * 0.010 + random.randint(-30, 50))

    # IDR more common for high-debt / low-salary grads
    idr_prob = 0.20
    if total_debt > 80000:
        idr_prob += 0.25
    if emp_type in ("Nonprofit", "State/Local Gov", "Academic", "Federal"):
        idr_prob += 0.15
    idr = 1 if random.random() < idr_prob else 0

    # PSLF eligibility (public service employers)
    pslf_prob = 0.0
    if emp_type in ("Federal", "State/Local Gov", "Nonprofit", "Academic"):
        pslf_prob = 0.70 if idr else 0.35
    forgiveness = 1 if random.random() < pslf_prob else 0

    debt_rows.append((grad_id, total_debt, monthly, idr, forgiveness))

cur.executemany(
    """INSERT INTO employment
       (graduate_id, employer_type, job_title, concentration_match,
        time_to_employment_days, starting_salary, remote_option)
       VALUES (%s,%s,%s,%s,%s,%s,%s)""",
    employment_rows
)
cur.executemany(
    """INSERT INTO loan_debt
       (graduate_id, total_debt, monthly_payment, income_driven_repayment,
        loan_forgiveness_eligible)
       VALUES (%s,%s,%s,%s,%s)""",
    debt_rows
)
conn.commit()

# ── Row counts ────────────────────────────────────────────────────────────────
print("\nRow counts:")
for table in ["graduates", "employment", "loan_debt"]:
    cur.execute(f"SELECT COUNT(*) FROM {table}")
    print(f"  {table:<12} {cur.fetchone()[0]:>5} rows")

cur.close()
conn.close()
print("\nDone.")
