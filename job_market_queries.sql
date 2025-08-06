-- job_market_queries.sql
-- Comprehensive SQL queries for job market analysis

-- =====================================================
-- DATABASE SCHEMA CREATION
-- =====================================================

-- Create the main job postings table
CREATE TABLE IF NOT EXISTS job_postings (
    job_id VARCHAR(20) PRIMARY KEY,
    job_title VARCHAR(200) NOT NULL,
    job_title_standard VARCHAR(100) NOT NULL,
    company VARCHAR(200) NOT NULL,
    location VARCHAR(200),
    city VARCHAR(100),
    state VARCHAR(50),
    salary VARCHAR(100),
    salary_clean DECIMAL(10,2),
    job_description TEXT,
    skills_text TEXT,
    skills_count INTEGER DEFAULT 0,
    experience_level VARCHAR(50),
    date_posted DATE,
    remote_option VARCHAR(20),
    days_since_posted INTEGER
);

-- Create indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_job_title ON job_postings(job_title_standard);
CREATE INDEX IF NOT EXISTS idx_location ON job_postings(city, state);
CREATE INDEX IF NOT EXISTS idx_salary ON job_postings(salary_clean);
CREATE INDEX IF NOT EXISTS idx_company ON job_postings(company);
CREATE INDEX IF NOT EXISTS idx_date ON job_postings(date_posted);
CREATE INDEX IF NOT EXISTS idx_experience ON job_postings(experience_level);

-- =====================================================
-- SALARY ANALYSIS QUERIES
-- =====================================================

-- Query 1: Average salary by job title
SELECT 
    job_title_standard,
    COUNT(*) as job_count,
    ROUND(AVG(salary_clean), 2) as avg_salary,
-- ROUND(MEDIAN(salary_clean), 2) as median_salary,    ROUND(MIN(salary_clean), 2) as min_salary,
    ROUND(MAX(salary_clean), 2) as max_salary,
-- ROUND(STDEV(salary_clean), 2) as salary_std_devFROM job_postings 
WHERE salary_clean IS NOT NULL
GROUP BY job_title_standard
HAVING job_count >= 20
ORDER BY avg_salary DESC;



-- Query 3: Salary by experience level
SELECT 
    experience_level,
    job_title_standard,
    COUNT(*) as job_count,
    ROUND(AVG(salary_clean), 2) as avg_salary,
-- ROUND(MEDIAN(salary_clean), 2) as median_salary
FROM job_postings 
WHERE salary_clean IS NOT NULL 
    AND experience_level IS NOT NULL
GROUP BY experience_level, job_title_standard
HAVING job_count >= 10
ORDER BY job_title_standard, 
    CASE experience_level 
        WHEN 'Entry' THEN 1 
        WHEN 'Mid' THEN 2 
        WHEN 'Senior' THEN 3 
        WHEN 'Lead' THEN 4 
    END;

-- =====================================================
-- GEOGRAPHIC ANALYSIS QUERIES
-- =====================================================

-- Query 4: Top paying cities (minimum 15 jobs)
SELECT 
    city,
    state,
    COUNT(*) as job_count,
    ROUND(AVG(salary_clean), 2) as avg_salary,
-- ROUND(MEDIAN(salary_clean), 2) as median_salary,
    ROUND(AVG(skills_count), 1) as avg_skills_required
FROM job_postings 
WHERE salary_clean IS NOT NULL
GROUP BY city, state
HAVING job_count >= 15
ORDER BY avg_salary DESC
LIMIT 20;

-- Query 5: Geographic salary distribution by job title
SELECT 
    city,
    state,
    job_title_standard,
    COUNT(*) as job_count,
    ROUND(AVG(salary_clean), 2) as avg_salary
FROM job_postings 
WHERE salary_clean IS NOT NULL
GROUP BY city, state, job_title_standard
HAVING job_count >= 5
ORDER BY job_title_standard, avg_salary DESC;

-- Query 6: Cost of living adjusted analysis (using SF as baseline)
WITH city_salary_baseline AS (
    SELECT 
        city,
        state,
        ROUND(AVG(salary_clean), 2) as avg_salary,
        COUNT(*) as job_count
    FROM job_postings 
    WHERE salary_clean IS NOT NULL
    GROUP BY city, state
    HAVING job_count >= 10
),
sf_baseline AS (
    SELECT avg_salary as sf_avg_salary
    FROM city_salary_baseline 
    WHERE city = 'San Francisco' AND state = 'CA'
)
SELECT 
    csb.city,
    csb.state,
    csb.job_count,
    csb.avg_salary,
    ROUND((csb.avg_salary / sf.sf_avg_salary) * 100, 1) as salary_index_vs_sf
FROM city_salary_baseline csb
CROSS JOIN sf_baseline sf
ORDER BY salary_index_vs_sf DESC;

-- =====================================================
-- SKILLS ANALYSIS QUERIES
-- =====================================================

-- Query 7: Skills demand analysis
WITH skill_counts AS (
    SELECT 
        'python' as skill_name,
        COUNT(*) as job_count,
        ROUND(AVG(salary_clean), 2) as avg_salary_with_skill
    FROM job_postings 
    WHERE skills_text LIKE '%python%' AND salary_clean IS NOT NULL
    
    UNION ALL
    
    SELECT 
        'sql' as skill_name,
        COUNT(*) as job_count,
        ROUND(AVG(salary_clean), 2) as avg_salary_with_skill
    FROM job_postings 
    WHERE skills_text LIKE '%sql%' AND salary_clean IS NOT NULL
    
    UNION ALL
    
    SELECT 
        'tableau' as skill_name,
        COUNT(*) as job_count,
        ROUND(AVG(salary_clean), 2) as avg_salary_with_skill
    FROM job_postings 
    WHERE skills_text LIKE '%tableau%' AND salary_clean IS NOT NULL
    
    UNION ALL
    
    SELECT 
        'machine_learning' as skill_name,
        COUNT(*) as job_count,
        ROUND(AVG(salary_clean), 2) as avg_salary_with_skill
    FROM job_postings 
    WHERE skills_text LIKE '%machine_learning%' AND salary_clean IS NOT NULL
    
    UNION ALL
    
    SELECT 
        'aws' as skill_name,
        COUNT(*) as job_count,
        ROUND(AVG(salary_clean), 2) as avg_salary_with_skill
    FROM job_postings 
    WHERE skills_text LIKE '%aws%' AND salary_clean IS NOT NULL
    
    UNION ALL
    
    SELECT 
        'r' as skill_name,
        COUNT(*) as job_count,
        ROUND(AVG(salary_clean), 2) as avg_salary_with_skill
    FROM job_postings 
    WHERE skills_text LIKE '%r%' AND salary_clean IS NOT NULL
),
overall_avg AS (
    SELECT ROUND(AVG(salary_clean), 2) as overall_avg_salary
    FROM job_postings 
    WHERE salary_clean IS NOT NULL
)
SELECT 
    sc.skill_name,
    sc.job_count,
    ROUND((sc.job_count * 100.0 / (SELECT COUNT(*) FROM job_postings)), 1) as demand_percentage,
    sc.avg_salary_with_skill,
    oa.overall_avg_salary,
    ROUND(sc.avg_salary_with_skill - oa.overall_avg_salary, 2) as salary_premium,
    ROUND(((sc.avg_salary_with_skill - oa.overall_avg_salary) / oa.overall_avg_salary) * 100, 1) as premium_percentage
FROM skill_counts sc
CROSS JOIN overall_avg oa
ORDER BY salary_premium DESC;

-- Query 8: Skills combinations analysis
SELECT 
    CASE 
        WHEN skills_text LIKE '%python%' AND skills_text LIKE '%sql%' AND skills_text LIKE '%machine_learning%' 
        THEN 'Python + SQL + ML'
        WHEN skills_text LIKE '%python%' AND skills_text LIKE '%sql%' 
        THEN 'Python + SQL'
        WHEN skills_text LIKE '%tableau%' AND skills_text LIKE '%sql%' 
        THEN 'Tableau + SQL'
        WHEN skills_text LIKE '%aws%' AND skills_text LIKE '%python%' 
        THEN 'AWS + Python'
        ELSE 'Other combinations'
    END as skill_combination,
    COUNT(*) as job_count,
    ROUND(AVG(salary_clean), 2) as avg_salary,
    -- ROUND(MEDIAN(salary_clean), 2) as median_salary,
FROM job_postings 
WHERE salary_clean IS NOT NULL
GROUP BY skill_combination
HAVING job_count >= 20
ORDER BY avg_salary DESC;

-- Query 9: Skills requirement by job level
SELECT 
    job_title_standard,
    experience_level,
    ROUND(AVG(skills_count), 1) as avg_skills_required,
    COUNT(*) as job_count
FROM job_postings 
WHERE experience_level IS NOT NULL
GROUP BY job_title_standard, experience_level
HAVING job_count >= 10
ORDER BY job_title_standard, 
    CASE experience_level 
        WHEN 'Entry' THEN 1 
        WHEN 'Mid' THEN 2 
        WHEN 'Senior' THEN 3 
        WHEN 'Lead' THEN 4 
    END;

-- =====================================================
-- COMPANY ANALYSIS QUERIES
-- =====================================================

-- Query 10: Top hiring companies
SELECT 
    company,
    COUNT(*) as total_jobs,
    COUNT(DISTINCT job_title_standard) as unique_roles,
    ROUND(AVG(salary_clean), 2) as avg_salary,
 --  ROUND(MEDIAN(salary_clean), 2) as median_salary,
    COUNT(DISTINCT city) as cities_hiring_in
FROM job_postings 
WHERE salary_clean IS NOT NULL
GROUP BY company
HAVING total_jobs >= 20
ORDER BY total_jobs DESC
LIMIT 25;

-- Query 11: Company salary competitiveness
WITH company_stats AS (
    SELECT 
        company,
        job_title_standard,
        ROUND(AVG(salary_clean), 2) as company_avg_salary,
        COUNT(*) as company_job_count
    FROM job_postings 
    WHERE salary_clean IS NOT NULL
    GROUP BY company, job_title_standard
    HAVING company_job_count >= 5
),
market_avg AS (
    SELECT 
        job_title_standard,
        ROUND(AVG(salary_clean), 2) as market_avg_salary
    FROM job_postings 
    WHERE salary_clean IS NOT NULL
    GROUP BY job_title_standard
)
SELECT 
    cs.company,
    cs.job_title_standard,
    cs.company_job_count,
    cs.company_avg_salary,
    ma.market_avg_salary,
    ROUND(cs.company_avg_salary - ma.market_avg_salary, 2) as salary_diff_vs_market,
    ROUND(((cs.company_avg_salary - ma.market_avg_salary) / ma.market_avg_salary) * 100, 1) as premium_percentage
FROM company_stats cs
JOIN market_avg ma ON cs.job_title_standard = ma.job_title_standard
ORDER BY premium_percentage DESC;

-- =====================================================
-- TIME-BASED ANALYSIS QUERIES
-- =====================================================

-- Query 12: Hiring trends over time
SELECT 
    strftime('%Y-%m', date_posted) as month_year,
    COUNT(*) as jobs_posted,
    COUNT(DISTINCT company) as active_companies,
    ROUND(AVG(salary_clean), 2) as avg_salary,
    ROUND(AVG(skills_count), 1) as avg_skills_required
FROM job_postings 
WHERE date_posted IS NOT NULL
GROUP BY strftime('%Y-%m', date_posted)
ORDER BY month_year;

-- Query 13: Recent vs older postings comparison
SELECT 
    CASE 
        WHEN days_since_posted <= 7 THEN 'Last Week'
        WHEN days_since_posted <= 30 THEN 'Last Month'
        WHEN days_since_posted <= 60 THEN 'Last 2 Months'
        ELSE 'Older'
    END as posting_age,
    COUNT(*) as job_count,
    ROUND(AVG(salary_clean), 2) as avg_salary,
    ROUND(AVG(skills_count), 1) as avg_skills_required
FROM job_postings 
WHERE days_since_posted IS NOT NULL AND salary_clean IS NOT NULL
GROUP BY posting_age
ORDER BY 
    CASE posting_age
        WHEN 'Last Week' THEN 1
        WHEN 'Last Month' THEN 2
        WHEN 'Last 2 Months' THEN 3
        WHEN 'Older' THEN 4
    END;

-- =====================================================
-- ENTRY-LEVEL ANALYSIS QUERIES
-- =====================================================

-- Query 14: Best opportunities for entry-level candidates
SELECT 
    city,
    state,
    job_title_standard,
    COUNT(*) as entry_level_jobs,
    ROUND(AVG(salary_clean), 2) as avg_entry_salary,
    ROUND(AVG(skills_count), 1) as avg_skills_required,
    COUNT(DISTINCT company) as hiring_companies
FROM job_postings 
WHERE 
    (experience_level = 'Entry' OR 
     job_description LIKE '%junior%' OR 
     job_description LIKE '%entry%' OR
     job_description LIKE '%0-2 years%') AND
    salary_clean BETWEEN 40000 AND 85000
GROUP BY city, state, job_title_standard
HAVING entry_level_jobs >= 3
ORDER BY avg_entry_salary DESC;

-- Query 15: Skills most important for entry-level positions
WITH entry_jobs AS (
    SELECT *
    FROM job_postings 
    WHERE 
        (experience_level = 'Entry' OR 
         job_description LIKE '%junior%' OR 
         job_description LIKE '%entry%') AND
        salary_clean IS NOT NULL
)
SELECT 
    'python' as skill,
    COUNT(*) as mentions_in_entry_jobs,
    ROUND((COUNT(*) * 100.0 / (SELECT COUNT(*) FROM entry_jobs)), 1) as percentage_of_entry_jobs,
    ROUND(AVG(salary_clean), 2) as avg_salary_when_required
FROM entry_jobs 
WHERE skills_text LIKE '%python%'

UNION ALL

SELECT 
    'sql' as skill,
    COUNT(*) as mentions_in_entry_jobs,
    ROUND((COUNT(*) * 100.0 / (SELECT COUNT(*) FROM entry_jobs)), 1) as percentage_of_entry_jobs,
    ROUND(AVG(salary_clean), 2) as avg_salary_when_required
FROM entry_jobs 
WHERE skills_text LIKE '%sql%'

UNION ALL

SELECT 
    'excel' as skill,
    COUNT(*) as mentions_in_entry_jobs,
    ROUND((COUNT(*) * 100.0 / (SELECT COUNT(*) FROM entry_jobs)), 1) as percentage_of_entry_jobs,
    ROUND(AVG(salary_clean), 2) as avg_salary_when_required
FROM entry_jobs 
WHERE skills_text LIKE '%excel%'

UNION ALL

SELECT 
    'tableau' as skill,
    COUNT(*) as mentions_in_entry_jobs,
    ROUND((COUNT(*) * 100.0 / (SELECT COUNT(*) FROM entry_jobs)), 1) as percentage_of_entry_jobs,
    ROUND(AVG(salary_clean), 2) as avg_salary_when_required
FROM entry_jobs 
WHERE skills_text LIKE '%tableau%'

ORDER BY percentage_of_entry_jobs DESC;

-- =====================================================
-- REMOTE WORK ANALYSIS QUERIES
-- =====================================================

-- Query 16: Remote work salary comparison
SELECT 
    remote_option,
    job_title_standard,
    COUNT(*) as job_count,
    ROUND(AVG(salary_clean), 2) as avg_salary,
  --  ROUND(MEDIAN(salary_clean), 2) as median_salary
FROM job_postings 
WHERE salary_clean IS NOT NULL AND remote_option IS NOT NULL
GROUP BY remote_option, job_title_standard
HAVING job_count >= 10
ORDER BY job_title_standard, avg_salary DESC;

-- Query 17: Remote work availability by location
SELECT 
    city,
    state,
    COUNT(*) as total_jobs,
    SUM(CASE WHEN remote_option IN ('Yes', 'Hybrid') THEN 1 ELSE 0 END) as remote_jobs,
    ROUND((SUM(CASE WHEN remote_option IN ('Yes', 'Hybrid') THEN 1 ELSE 0 END) * 100.0 / COUNT(*)), 1) as remote_percentage
FROM job_postings 
WHERE remote_option IS NOT NULL
GROUP BY city, state
HAVING total_jobs >= 20
ORDER BY remote_percentage DESC;

-- =====================================================
-- COMPETITIVE ANALYSIS QUERIES
-- =====================================================

-- Query 18: Market competitiveness index
WITH job_competition AS (
    SELECT 
        city,
        state,
        job_title_standard,
        COUNT(*) as available_positions,
        ROUND(AVG(salary_clean), 2) as avg_salary,
        ROUND(AVG(skills_count), 1) as avg_skills_required
    FROM job_postings 
    WHERE salary_clean IS NOT NULL
    GROUP BY city, state, job_title_standard
    HAVING available_positions >= 5
)
SELECT 
    city,
    state,
    job_title_standard,
    available_positions,
    avg_salary,
    avg_skills_required,
    CASE 
        WHEN available_positions >= 50 AND avg_skills_required <= 3 THEN 'Low Competition'
        WHEN available_positions >= 20 AND avg_skills_required <= 4 THEN 'Medium Competition'
        ELSE 'High Competition'
    END as competition_level
FROM job_competition
ORDER BY city, avg_salary DESC;

-- Query 19: Salary growth potential analysis
SELECT 
    job_title_standard,
    COUNT(*) as total_positions,
    
    -- Entry level stats
    COUNT(CASE WHEN experience_level = 'Entry' THEN 1 END) as entry_positions,
    ROUND(AVG(CASE WHEN experience_level = 'Entry' THEN salary_clean END), 2) as entry_avg_salary,
    
    -- Senior level stats  
    COUNT(CASE WHEN experience_level = 'Senior' THEN 1 END) as senior_positions,
    ROUND(AVG(CASE WHEN experience_level = 'Senior' THEN salary_clean END), 2) as senior_avg_salary,
    
    -- Growth calculation
    ROUND(
        AVG(CASE WHEN experience_level = 'Senior' THEN salary_clean END) - 
        AVG(CASE WHEN experience_level = 'Entry' THEN salary_clean END), 2
    ) as salary_growth_potential,
    
    ROUND(
        ((AVG(CASE WHEN experience_level = 'Senior' THEN salary_clean END) - 
          AVG(CASE WHEN experience_level = 'Entry' THEN salary_clean END)) /
         AVG(CASE WHEN experience_level = 'Entry' THEN salary_clean END)) * 100, 1
    ) as growth_percentage

FROM job_postings 
WHERE salary_clean IS NOT NULL 
    AND experience_level IN ('Entry', 'Senior')
GROUP BY job_title_standard
HAVING entry_positions >= 10 AND senior_positions >= 10
ORDER BY growth_percentage DESC;

-- =====================================================
-- BUSINESS INTELLIGENCE SUMMARY QUERIES
-- =====================================================

-- Query 20: Executive dashboard summary
SELECT 
    'Total Job Postings' as metric,
    COUNT(*)::text as value,
    '' as additional_info
FROM job_postings

UNION ALL

SELECT 
    'Average Salary' as metric,
    ' || ROUND(AVG(salary_clean), 0)::text as value,
    'Across all roles' as additional_info
FROM job_postings 
WHERE salary_clean IS NOT NULL

UNION ALL

SELECT 
    'Top Paying Role' as metric,
    job_title_standard as value,
    ' || ROUND(MAX(avg_sal), 0)::text as additional_info
FROM (
    SELECT 
        job_title_standard,
        AVG(salary_clean) as avg_sal
    FROM job_postings 
    WHERE salary_clean IS NOT NULL
    GROUP BY job_title_standard
) sub
GROUP BY job_title_standard
HAVING AVG(avg_sal) = (
    SELECT MAX(avg_salary) FROM (
        SELECT AVG(salary_clean) as avg_salary
        FROM job_postings 
        WHERE salary_clean IS NOT NULL
        GROUP BY job_title_standard
    )
)

UNION ALL

SELECT 
    'Most Active City' as metric,
    city || ', ' || state as value,
    COUNT(*)::text || ' jobs' as additional_info
FROM job_postings 
GROUP BY city, state
ORDER BY COUNT(*) DESC
LIMIT 1;

-- =====================================================
-- VIEWS FOR TABLEAU/BI TOOLS
-- =====================================================

-- Create views for easier BI tool integration
CREATE VIEW IF NOT EXISTS vw_salary_analysis AS
SELECT 
    job_title_standard,
    city,
    state,
    experience_level,
    salary_clean,
    skills_count,
    skills_text,
    company,
    date_posted,
    remote_option
FROM job_postings 
WHERE salary_clean IS NOT NULL;

CREATE VIEW IF NOT EXISTS vw_skills_matrix AS
SELECT 
    job_id,
    job_title_standard,
    salary_clean,
    CASE WHEN skills_text LIKE '%python%' THEN 1 ELSE 0 END as has_python,
    CASE WHEN skills_text LIKE '%sql%' THEN 1 ELSE 0 END as has_sql,
    CASE WHEN skills_text LIKE '%tableau%' THEN 1 ELSE 0 END as has_tableau,
    CASE WHEN skills_text LIKE '%machine_learning%' THEN 1 ELSE 0 END as has_ml,
    CASE WHEN skills_text LIKE '%aws%' THEN 1 ELSE 0 END as has_aws,
    CASE WHEN skills_text LIKE '%excel%' THEN 1 ELSE 0 END as has_excel,
    CASE WHEN skills_text LIKE '%r%' THEN 1 ELSE 0 END as has_r,
    CASE WHEN skills_text LIKE '%power_bi%' THEN 1 ELSE 0 END as has_powerbi
FROM job_postings 
WHERE salary_clean IS NOT NULL;

CREATE VIEW IF NOT EXISTS vw_geographic_summary AS
SELECT 
    city,
    state,
    COUNT(*) as job_count,
    ROUND(AVG(salary_clean), 2) as avg_salary,
    COUNT(DISTINCT company) as unique_companies,
    COUNT(DISTINCT job_title_standard) as unique_roles,
    ROUND(AVG(skills_count), 1) as avg_skills_required
FROM job_postings 
WHERE salary_clean IS NOT NULL
GROUP BY city, state
HAVING job_count >= 5;