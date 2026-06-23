-- MPH Graduate Outcome Tracker – Database Schema

CREATE TABLE graduates (
    graduate_id     SERIAL PRIMARY KEY,
    graduation_year INTEGER NOT NULL,
    concentration   TEXT NOT NULL,
    school_tier     TEXT NOT NULL,  -- 'T10', 'T11-25', 'T26-50', 'Unranked'
    gpa_range       TEXT NOT NULL,  -- '3.7-4.0', '3.3-3.6', '3.0-3.2', 'Below 3.0'
    state_of_school TEXT NOT NULL,
    had_practicum   INTEGER NOT NULL DEFAULT 0,
    had_internship  INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE employment (
    employment_id            SERIAL PRIMARY KEY,
    graduate_id              INTEGER REFERENCES graduates(graduate_id),
    employer_type            TEXT NOT NULL,  -- 'Federal', 'State/Local Gov', 'Nonprofit', 'Academic', 'Private', 'Still Searching'
    job_title                TEXT NOT NULL,
    concentration_match      TEXT NOT NULL,  -- 'Direct Match', 'Related', 'Unrelated'
    time_to_employment_days  INTEGER,
    starting_salary          INTEGER,
    remote_option            TEXT NOT NULL
);

CREATE TABLE loan_debt (
    debt_id                  SERIAL PRIMARY KEY,
    graduate_id              INTEGER REFERENCES graduates(graduate_id),
    total_debt               INTEGER NOT NULL,
    monthly_payment          INTEGER NOT NULL,
    income_driven_repayment  INTEGER NOT NULL DEFAULT 0,
    loan_forgiveness_eligible INTEGER NOT NULL DEFAULT 0
);
