# MPH Graduate Outcome Tracker

SQL analysis of 500 simulated MPH graduates (2019–2024) tracking employment outcomes, salary, debt, and time to hire across school tiers, concentrations, and demographic factors.

## Key Findings

- **T10 grads earn $33k more on average and find jobs 4x faster than Unranked grads (34 days vs 139 days)**
- **Practicum experience cuts job search time by 40 days; internship cuts it by 40 days**
- **2023 grads had the hardest time — 25.6% still searching, nearly double the 2019–2022 average**
- **High GPA (3.7+) grads are 4x more likely to land Federal or Academic placements than Below 3.0 grads**

## SQL Concepts Covered

`SERIAL` · Multi-table `JOIN`s · Window functions (`SUM OVER`) · `NULLIF` · `CASE` statements · `ROUND(AVG(...))` · Debt-to-salary ratio · Date arithmetic · Subqueries

## Project Structure

| File | Description |
|------|-------------|
| `01_schema.sql` | Table definitions for `graduates`, `employment`, `loan_debt` |
| `02_queries.sql` | 15 analytical queries covering salary, debt, time to hire, employer placement, and concentration outcomes |
| `seed.py` | Python script to populate the database with 500 epidemiologically-weighted graduate records |

## Setup

**Prerequisites:** PostgreSQL, Python 3, psycopg2-binary

```bash
# Create the database
psql -U <user> -c "CREATE DATABASE mph_outcomes;"

# Apply schema
psql -U <user> -d mph_outcomes -f 01_schema.sql

# Seed data (uses random.seed(42) for reproducibility)
pip install psycopg2-binary
python seed.py

# Run queries
psql -U <user> -d mph_outcomes -f 02_queries.sql
```

## Dataset Overview

| Dimension | Detail |
|-----------|--------|
| Total graduates | 500 (2019–2024) |
| School tiers | T10, T11-25, T26-50, Unranked |
| Concentrations | Epidemiology, Biostatistics, Health Policy, Global Health, Environmental Health, Community Health, Health Management, Social & Behavioral Health |
| Employer types | Federal, State/Local Gov, Nonprofit, Academic, Private, Still Searching |
| Debt tracked | Total debt, monthly payment, IDR enrollment, PSLF eligibility |
