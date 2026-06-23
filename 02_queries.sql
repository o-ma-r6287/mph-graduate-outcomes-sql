-- Q1. Preview graduates
SELECT * FROM graduates LIMIT 10;

-- Q2. Graduate count by year and concentration
SELECT graduation_year, concentration, COUNT(*) AS graduates
FROM graduates
GROUP BY graduation_year, concentration
ORDER BY graduation_year, graduates DESC;

-- Q3. Average starting salary by school tier
SELECT school_tier,
       ROUND(AVG(e.starting_salary)) AS avg_salary,
       ROUND(AVG(e.time_to_employment_days)) AS avg_days_to_hire
FROM graduates g
JOIN employment e ON g.graduate_id = e.graduate_id
WHERE e.starting_salary IS NOT NULL
GROUP BY school_tier
ORDER BY avg_salary DESC;

-- Q4. Employer type distribution
SELECT employer_type, COUNT(*) AS count,
       ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 1) AS pct
FROM employment
GROUP BY employer_type ORDER BY count DESC;

-- Q5. Concentration match rate by school tier
SELECT g.school_tier,
       ROUND(SUM(CASE WHEN e.concentration_match = 'Direct Match' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) AS direct_match_pct
FROM graduates g
JOIN employment e ON g.graduate_id = e.graduate_id
GROUP BY g.school_tier ORDER BY direct_match_pct DESC;

-- Q6. Impact of practicum on time to employment
SELECT g.had_practicum,
       ROUND(AVG(e.time_to_employment_days)) AS avg_days_to_hire,
       ROUND(AVG(e.starting_salary)) AS avg_salary
FROM graduates g
JOIN employment e ON g.graduate_id = e.graduate_id
WHERE e.employer_type != 'Still Searching'
GROUP BY g.had_practicum;

-- Q7. Impact of internship on time to employment
SELECT g.had_internship,
       ROUND(AVG(e.time_to_employment_days)) AS avg_days_to_hire,
       ROUND(AVG(e.starting_salary)) AS avg_salary
FROM graduates g
JOIN employment e ON g.graduate_id = e.graduate_id
WHERE e.employer_type != 'Still Searching'
GROUP BY g.had_internship;

-- Q8. Still searching rate by graduation year
SELECT g.graduation_year,
       COUNT(*) AS total,
       SUM(CASE WHEN e.employer_type = 'Still Searching' THEN 1 ELSE 0 END) AS still_searching,
       ROUND(SUM(CASE WHEN e.employer_type = 'Still Searching' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) AS pct
FROM graduates g
JOIN employment e ON g.graduate_id = e.graduate_id
GROUP BY g.graduation_year ORDER BY g.graduation_year;

-- Q9. Average debt by school tier
SELECT g.school_tier,
       ROUND(AVG(ld.total_debt)) AS avg_debt,
       ROUND(AVG(ld.monthly_payment)) AS avg_monthly_payment,
       ROUND(AVG(e.starting_salary)) AS avg_salary
FROM graduates g
JOIN loan_debt ld ON g.graduate_id = ld.graduate_id
JOIN employment e ON g.graduate_id = e.graduate_id
WHERE e.starting_salary IS NOT NULL
GROUP BY g.school_tier ORDER BY avg_debt DESC;

-- Q10. Loan forgiveness eligibility by employer type
SELECT e.employer_type,
       COUNT(*) AS total,
       SUM(ld.loan_forgiveness_eligible) AS forgiveness_eligible,
       ROUND(AVG(ld.loan_forgiveness_eligible) * 100, 1) AS eligible_pct
FROM employment e
JOIN loan_debt ld ON e.graduate_id = ld.graduate_id
GROUP BY e.employer_type ORDER BY eligible_pct DESC;

-- Q11. Salary by concentration
SELECT g.concentration,
       ROUND(AVG(e.starting_salary)) AS avg_salary,
       ROUND(MIN(e.starting_salary)) AS min_salary,
       ROUND(MAX(e.starting_salary)) AS max_salary
FROM graduates g
JOIN employment e ON g.graduate_id = e.graduate_id
WHERE e.starting_salary IS NOT NULL
GROUP BY g.concentration ORDER BY avg_salary DESC;

-- Q12. Remote work rate by concentration
SELECT g.concentration,
       ROUND(SUM(CASE WHEN e.remote_option = 'Remote' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) AS remote_pct
FROM graduates g
JOIN employment e ON g.graduate_id = e.graduate_id
GROUP BY g.concentration ORDER BY remote_pct DESC;

-- Q13. GPA impact on federal and academic placement
SELECT g.gpa_range,
       COUNT(*) AS total,
       ROUND(SUM(CASE WHEN e.employer_type IN ('Federal', 'Academic') THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) AS fed_academic_pct
FROM graduates g
JOIN employment e ON g.graduate_id = e.graduate_id
GROUP BY g.gpa_range
ORDER BY CASE g.gpa_range WHEN '3.7-4.0' THEN 1 WHEN '3.3-3.6' THEN 2 WHEN '3.0-3.2' THEN 3 WHEN 'Below 3.0' THEN 4 END;

-- Q14. Debt-to-salary ratio by school tier
SELECT g.school_tier,
       ROUND(AVG(ld.total_debt::numeric / NULLIF(e.starting_salary, 0)), 2) AS debt_to_salary_ratio
FROM graduates g
JOIN loan_debt ld ON g.graduate_id = ld.graduate_id
JOIN employment e ON g.graduate_id = e.graduate_id
WHERE e.starting_salary IS NOT NULL
GROUP BY g.school_tier ORDER BY debt_to_salary_ratio DESC;

-- Q15. Full outcome profile by concentration
SELECT g.concentration,
       COUNT(*) AS graduates,
       ROUND(AVG(e.starting_salary)) AS avg_salary,
       ROUND(AVG(e.time_to_employment_days)) AS avg_days_to_hire,
       ROUND(AVG(ld.total_debt)) AS avg_debt,
       ROUND(AVG(ld.total_debt::numeric / NULLIF(e.starting_salary, 0)), 2) AS debt_to_salary_ratio,
       ROUND(SUM(CASE WHEN e.remote_option = 'Remote' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) AS remote_pct,
       ROUND(SUM(CASE WHEN e.employer_type = 'Still Searching' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) AS still_searching_pct
FROM graduates g
JOIN employment e ON g.graduate_id = e.graduate_id
JOIN loan_debt ld ON g.graduate_id = ld.graduate_id
GROUP BY g.concentration ORDER BY avg_salary DESC;
