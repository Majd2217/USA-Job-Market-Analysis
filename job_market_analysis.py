# job_market_analysis.py
"""
Complete Job Market Analysis Pipeline
This script performs end-to-end analysis of job posting data
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import sqlite3
from datetime import datetime, timedelta
import re
import warnings
import random
from typing import List, Dict, Any

warnings.filterwarnings('ignore')
plt.style.use('seaborn-v0_8')


class JobMarketAnalyzer:
    def __init__(self, data_path: str = None):
        self.data_path = data_path
        self.df = None
        self.df_clean = None
        
    def generate_sample_data(self, n_records: int = 5000) -> pd.DataFrame:
        """Generate realistic sample job posting data"""
        print(f"Generating {n_records} sample job postings...")
        
        # Job titles and their typical salary ranges
        job_data = {
            'Data Scientist': (85000, 150000),
            'Data Analyst': (55000, 95000),
            'Data Engineer': (80000, 140000),
            'ML Engineer': (90000, 160000),
            'Software Engineer': (75000, 135000),
            'Product Manager': (95000, 165000),
            'Business Analyst': (60000, 100000),
            'Research Scientist': (100000, 180000)
        }
        
        # Cities with relative job market sizes
        cities = [
            ('San Francisco', 'CA', 0.15),
            ('New York', 'NY', 0.12),
            ('Seattle', 'WA', 0.08),
            ('Austin', 'TX', 0.06),
            ('Boston', 'MA', 0.05),
            ('Chicago', 'IL', 0.05),
            ('Los Angeles', 'CA', 0.07),
            ('Denver', 'CO', 0.04),
            ('Atlanta', 'GA', 0.04),
            ('Washington', 'DC', 0.05),
            ('Portland', 'OR', 0.02),
            ('Dallas', 'TX', 0.03),
            ('Miami', 'FL', 0.02),
            ('Phoenix', 'AZ', 0.02),
            ('Other', 'Various', 0.20)
        ]
        
        companies = [
            'Google', 'Microsoft', 'Amazon', 'Meta', 'Apple', 'Netflix',
            'Uber', 'Airbnb', 'Spotify', 'Tesla', 'IBM', 'Oracle',
            'Salesforce', 'Adobe', 'Intel', 'NVIDIA', 'Palantir',
            'DataBricks', 'Snowflake', 'MongoDB', 'Startup Inc',
            'TechCorp', 'DataSolutions', 'InnovateLab', 'Future Systems'
        ]
        
        skills_pool = {
            'python': 0.7,
            'sql': 0.8,
            'r': 0.3,
            'tableau': 0.4,
            'power_bi': 0.3,
            'excel': 0.6,
            'machine_learning': 0.5,
            'aws': 0.4,
            'azure': 0.3,
            'spark': 0.2,
            'hadoop': 0.15,
            'docker': 0.25,
            'kubernetes': 0.15,
            'git': 0.6
        }
        
        experience_levels = ['Entry', 'Mid', 'Senior', 'Lead']
        experience_weights = [0.2, 0.4, 0.3, 0.1]
        
        # Generate records
        records = []
        for i in range(n_records):
            # Select job title
            job_title = random.choice(list(job_data.keys()))
            salary_min, salary_max = job_data[job_title]
            
            # Generate salary with some randomness
            base_salary = random.randint(salary_min, salary_max)
            
            # Select city
            city_weights = [weight for _, _, weight in cities]
            city, state, _ = random.choices(cities, weights=city_weights)[0]
            
            # Adjust salary based on location
            if city in ['San Francisco', 'New York', 'Seattle']:
                base_salary *= random.uniform(1.1, 1.3)
            elif city in ['Austin', 'Boston', 'Los Angeles']:
                base_salary *= random.uniform(1.05, 1.15)
            
            # Select experience level
            exp_level = random.choices(experience_levels, weights=experience_weights)[0]
            if exp_level == 'Entry':
                base_salary *= random.uniform(0.7, 0.9)
            elif exp_level == 'Senior':
                base_salary *= random.uniform(1.1, 1.3)
            elif exp_level == 'Lead':
                base_salary *= random.uniform(1.3, 1.6)
            
            # Generate skills
            job_skills = []
            for skill, prob in skills_pool.items():
                if random.random() < prob:
                    job_skills.append(skill)
            
            # Create job description
            skills_text = ', '.join(job_skills)
            description_templates = [
                f"Looking for a {exp_level} {job_title} with expertise in {skills_text}.",
                f"Join our team as a {job_title}! Required skills: {skills_text}.",
                f"We're hiring a {job_title} ({exp_level} level). Key skills: {skills_text}."
            ]
            
            record = {
                'job_id': f'JOB_{i+1:05d}',
                'job_title': job_title,
                'company': random.choice(companies),
                'location': f"{city}, {state}",
                'salary': f"${int(base_salary):,}",
                'job_description': random.choice(description_templates),
                'experience_level': exp_level,
                'date_posted': (datetime.now() - timedelta(days=random.randint(1, 90))).strftime('%Y-%m-%d'),
                'remote_option': random.choice(['Yes', 'No', 'Hybrid'])
            }
            
            records.append(record)
        
        df = pd.DataFrame(records)
        print(f"Generated {len(df)} job postings with {len(df.columns)} features")
        return df
    
    def load_data(self) -> pd.DataFrame:
        """Load data from file or generate sample data"""
        if self.data_path and pd.io.common.file_exists(self.data_path):
            print(f"Loading data from {self.data_path}")
            self.df = pd.read_csv(self.data_path)
        else:
            print("No data file found. Generating sample data...")
            self.df = self.generate_sample_data()
        
        print(f"Loaded dataset shape: {self.df.shape}")
        return self.df
    
    def clean_salary(self, salary_str: str) -> float:
        """Extract numeric salary from string format"""
        if pd.isna(salary_str):
            return None
        
        # Remove common prefixes/suffixes and convert
        salary_str = str(salary_str).replace('$', '').replace(',', '')
        
        # Handle 'K' notation
        if 'K' in salary_str.upper():
            salary_str = salary_str.upper().replace('K', '000')
        
        # Extract numbers
        numbers = re.findall(r'\d+', salary_str)
        if not numbers:
            return None
        
        # Handle ranges (take average)
        if len(numbers) >= 2:
            return (float(numbers[0]) + float(numbers[1])) / 2
        else:
            return float(numbers[0])
    
    def standardize_job_title(self, title: str) -> str:
        """Standardize job titles for better grouping"""
        if pd.isna(title):
            return 'Unknown'
        
        title_lower = str(title).lower().strip()
        
        # Define title mappings
        title_mappings = {
            'Data Scientist': ['data scientist', 'data science', 'research scientist'],
            'Data Analyst': ['data analyst', 'business analyst', 'analyst'],
            'Data Engineer': ['data engineer', 'etl engineer', 'pipeline engineer'],
            'ML Engineer': ['machine learning', 'ml engineer', 'ai engineer'],
            'Software Engineer': ['software engineer', 'developer', 'programmer', 'swe'],
            'Product Manager': ['product manager', 'pm', 'product owner'],
            'Research Scientist': ['research scientist', 'scientist']
        }
        
        for standard_title, keywords in title_mappings.items():
            if any(keyword in title_lower for keyword in keywords):
                return standard_title
        
        return 'Other'
    
    def extract_skills(self, description: str) -> List[str]:
        """Extract technical skills from job description"""
        if pd.isna(description):
            return []
        
        description_lower = str(description).lower()
        
        # Define skill patterns
        skill_patterns = {
            'python': r'\bpython\b',
            'sql': r'\bsql\b|\bmysql\b|\bpostgresql\b|\bsqlite\b',
            'r': r'\br\b|\br programming\b',
            'tableau': r'\btableau\b',
            'power_bi': r'\bpower bi\b|\bpowerbi\b',
            'excel': r'\bexcel\b|\bspreadsheet\b',
            'machine_learning': r'\bmachine learning\b|\bml\b|\bscikit-learn\b|\btensorflow\b|\bpytorch\b',
            'aws': r'\baws\b|\bamazon web services\b',
            'azure': r'\bazure\b|\bmicrosoft azure\b',
            'spark': r'\bspark\b|\bpyspark\b',
            'hadoop': r'\bhadoop\b',
            'docker': r'\bdocker\b',
            'kubernetes': r'\bkubernetes\b|\bk8s\b',
            'git': r'\bgit\b|\bgithub\b|\bversion control\b'
        }
        
        found_skills = []
        for skill_name, pattern in skill_patterns.items():
            if re.search(pattern, description_lower):
                found_skills.append(skill_name)
        
        return found_skills
    
    def clean_data(self) -> pd.DataFrame:
        """Perform comprehensive data cleaning"""
        print("Starting data cleaning process...")
        
        df = self.df.copy()
        initial_rows = len(df)
        
        # 1. Clean salary data
        df['salary_clean'] = df['salary'].apply(self.clean_salary)
        
        # 2. Standardize job titles
        df['job_title_standard'] = df['job_title'].apply(self.standardize_job_title)
        
        # 3. Extract skills
        df['skills'] = df['job_description'].apply(self.extract_skills)
        df['skills_count'] = df['skills'].apply(len)
        df['skills_text'] = df['skills'].apply(lambda x: ', '.join(x))
        
        # 4. Clean location data
        df[['city', 'state']] = df['location'].str.split(',', expand=True)
        df['city'] = df['city'].str.strip()
        df['state'] = df['state'].str.strip()
        
        # 5. Clean date data
        if 'date_posted' in df.columns:
            df['date_posted'] = pd.to_datetime(df['date_posted'], errors='coerce')
            df['days_since_posted'] = (datetime.now() - df['date_posted']).dt.days
        
        # 6. Remove outliers and invalid data
        # Remove salary outliers (keep between 30K and 300K)
        df = df[df['salary_clean'].notna()]
        df = df[df['salary_clean'].between(30000, 300000)]
        
        # Remove rows with missing critical data
        df = df.dropna(subset=['job_title_standard', 'city'])
        
        # Remove 'Unknown' job titles
        df = df[df['job_title_standard'] != 'Unknown']
        
        final_rows = len(df)
        print(f"Data cleaning complete:")
        print(f"  Initial rows: {initial_rows:,}")
        print(f"  Final rows: {final_rows:,}")
        print(f"  Removed: {initial_rows - final_rows:,} ({((initial_rows - final_rows) / initial_rows * 100):.1f}%)")
        
        self.df_clean = df
        return df
    
    def exploratory_analysis(self):
        """Perform comprehensive exploratory data analysis"""
        if self.df_clean is None:
            print("Please run clean_data() first")
            return
        
        df = self.df_clean
        print("=== EXPLORATORY DATA ANALYSIS ===\n")
        
        # Basic statistics
        print("1. DATASET OVERVIEW")
        print("-" * 50)
        print(f"Total job postings: {len(df):,}")
        print(f"Unique companies: {df['company'].nunique():,}")
        print(f"Unique cities: {df['city'].nunique():,}")
        print(f"Date range: {df['date_posted'].min()} to {df['date_posted'].max()}")
        print(f"Salary range: ${df['salary_clean'].min():,.0f} - ${df['salary_clean'].max():,.0f}")
        print()
        
        # Job title distribution
        print("2. JOB TITLE DISTRIBUTION")
        print("-" * 50)
        job_counts = df['job_title_standard'].value_counts()
        for title, count in job_counts.head(8).items():
            percentage = (count / len(df)) * 100
            print(f"{title:<20}: {count:>6,} ({percentage:>5.1f}%)")
        print()
        
        # Salary analysis
        print("3. SALARY ANALYSIS")
        print("-" * 50)
        salary_stats = df.groupby('job_title_standard')['salary_clean'].agg([
            'count', 'mean', 'median', 'std'
        ]).round(0)
        salary_stats.columns = ['Count', 'Mean', 'Median', 'Std Dev']
        salary_stats = salary_stats.sort_values('Median', ascending=False)
        print(salary_stats)
        print()
        
        # Geographic analysis
        print("4. GEOGRAPHIC DISTRIBUTION")
        print("-" * 50)
        city_stats = df.groupby(['city', 'state']).agg({
            'salary_clean': ['count', 'median'],
            'skills_count': 'mean'
        }).round(0)
        city_stats.columns = ['Job Count', 'Median Salary', 'Avg Skills Required']
        city_stats = city_stats[city_stats['Job Count'] >= 20].sort_values('Median Salary', ascending=False)
        print("Top cities by median salary (min 20 jobs):")
        print(city_stats.head(10))
        print()
        
        # Skills analysis
        print("5. SKILLS ANALYSIS")
        print("-" * 50)
        all_skills = []
        for skills_list in df['skills']:
            all_skills.extend(skills_list)
        
        skills_freq = pd.Series(all_skills).value_counts()
        print("Most in-demand skills:")
        for skill, count in skills_freq.head(10).items():
            percentage = (count / len(df)) * 100
            print(f"{skill:<20}: {count:>6,} jobs ({percentage:>5.1f}%)")
        print()
        
        # Skills vs Salary correlation
        print("6. SKILLS IMPACT ON SALARY")
        print("-" * 50)
        skills_salary = {}
        for skill in skills_freq.head(10).index:
            has_skill = df['skills'].apply(lambda x: skill in x)
            avg_salary_with = df[has_skill]['salary_clean'].mean()
            avg_salary_without = df[~has_skill]['salary_clean'].mean()
            salary_premium = avg_salary_with - avg_salary_without
            skills_salary[skill] = {
                'with_skill': avg_salary_with,
                'without_skill': avg_salary_without,
                'premium': salary_premium,
                'premium_pct': (salary_premium / avg_salary_without) * 100
            }
        
        skills_df = pd.DataFrame(skills_salary).T
        skills_df = skills_df.sort_values('premium', ascending=False)
        print("Salary premium by skill:")
        for skill, row in skills_df.iterrows():
            print(f"{skill:<20}: +${row['premium']:>7,.0f} ({row['premium_pct']:>5.1f}%)")
        print()
    
    def create_visualizations(self):
        """Create comprehensive visualizations"""
        if self.df_clean is None:
            print("Please run clean_data() first")
            return
        
        df = self.df_clean
        
        # Set up the plotting style
        plt.style.use('seaborn-v0_8')
        fig = plt.figure(figsize=(20, 24))
        
        # 1. Job Title Distribution
        plt.subplot(4, 3, 1)
        job_counts = df['job_title_standard'].value_counts()
        colors = plt.cm.Set3(np.linspace(0, 1, len(job_counts)))
        bars = plt.barh(job_counts.index, job_counts.values, color=colors)
        plt.title('Job Postings by Title', fontsize=14, fontweight='bold')
        plt.xlabel('Number of Postings')
        for i, bar in enumerate(bars):
            width = bar.get_width()
            plt.text(width + 50, bar.get_y() + bar.get_height()/2, 
                    f'{width:,}', ha='left', va='center', fontweight='bold')
        
        # 2. Salary Distribution
        plt.subplot(4, 3, 2)
        plt.hist(df['salary_clean'], bins=50, alpha=0.7, color='skyblue', edgecolor='black')
        plt.axvline(df['salary_clean'].mean(), color='red', linestyle='--', 
                   label=f'Mean: ${df["salary_clean"].mean():,.0f}')
        plt.axvline(df['salary_clean'].median(), color='orange', linestyle='--', 
                   label=f'Median: ${df["salary_clean"].median():,.0f}')
        plt.title('Salary Distribution', fontsize=14, fontweight='bold')
        plt.xlabel('Salary ($)')
        plt.ylabel('Frequency')
        plt.legend()
        
        # 3. Salary by Job Title (Box Plot)
        plt.subplot(4, 3, 3)
        salary_by_title = []
        labels = []
        for title in df['job_title_standard'].value_counts().index[:6]:
            salary_data = df[df['job_title_standard'] == title]['salary_clean']
            salary_by_title.append(salary_data)
            labels.append(title)
        
        box_plot = plt.boxplot(salary_by_title, labels=labels, patch_artist=True)
        colors = plt.cm.viridis(np.linspace(0, 1, len(box_plot['boxes'])))
        for patch, color in zip(box_plot['boxes'], colors):
            patch.set_facecolor(color)
        plt.title('Salary Distribution by Job Title', fontsize=14, fontweight='bold')
        plt.ylabel('Salary ($)')
        plt.xticks(rotation=45, ha='right')
        
        # 4. Top Skills
        plt.subplot(4, 3, 4)
        all_skills = []
        for skills_list in df['skills']:
            all_skills.extend(skills_list)
        skills_freq = pd.Series(all_skills).value_counts().head(10)
        
        bars = plt.barh(skills_freq.index, skills_freq.values, color='coral')
        plt.title('Most In-Demand Skills', fontsize=14, fontweight='bold')
        plt.xlabel('Frequency in Job Postings')
        for i, bar in enumerate(bars):
            width = bar.get_width()
            plt.text(width + 20, bar.get_y() + bar.get_height()/2, 
                    f'{width:,}', ha='left', va='center', fontweight='bold')
        
        # 5. Geographic Distribution
        plt.subplot(4, 3, 5)
        city_counts = df['city'].value_counts().head(12)
        plt.pie(city_counts.values, labels=city_counts.index, autopct='%1.1f%%', 
               startangle=90, colors=plt.cm.Set3(np.linspace(0, 1, len(city_counts))))
        plt.title('Job Distribution by City', fontsize=14, fontweight='bold')
        
        # 6. Salary vs Skills Count
        plt.subplot(4, 3, 6)
        plt.scatter(df['skills_count'], df['salary_clean'], alpha=0.6, color='green')
        
        # Add trend line
        z = np.polyfit(df['skills_count'], df['salary_clean'], 1)
        p = np.poly1d(z)
        plt.plot(df['skills_count'], p(df['skills_count']), "r--", alpha=0.8, linewidth=2)
        
        plt.title('Salary vs Number of Required Skills', fontsize=14, fontweight='bold')
        plt.xlabel('Number of Skills Required')
        plt.ylabel('Salary ($)')
        
        # Calculate correlation
        correlation = df['skills_count'].corr(df['salary_clean'])
        plt.text(0.05, 0.95, f'Correlation: {correlation:.2f}', 
                transform=plt.gca().transAxes, fontsize=12, 
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
        
        # 7. Experience Level Distribution
        plt.subplot(4, 3, 7)
        if 'experience_level' in df.columns:
            exp_counts = df['experience_level'].value_counts()
            plt.bar(exp_counts.index, exp_counts.values, color='lightblue', edgecolor='black')
            plt.title('Jobs by Experience Level', fontsize=14, fontweight='bold')
            plt.ylabel('Number of Jobs')
            for i, v in enumerate(exp_counts.values):
                plt.text(i, v + 50, f'{v:,}', ha='center', va='bottom', fontweight='bold')
        
        # 8. Salary Trends Over Time
        plt.subplot(4, 3, 8)
        if 'date_posted' in df.columns:
            df_time = df.copy()
            df_time['month_year'] = df_time['date_posted'].dt.to_period('M')
            monthly_salary = df_time.groupby('month_year')['salary_clean'].mean()
            monthly_salary.plot(kind='line', color='purple', linewidth=2, marker='o')
            plt.title('Average Salary Trends', fontsize=14, fontweight='bold')
            plt.ylabel('Average Salary ($)')
            plt.xticks(rotation=45)
        
        # 9. Skills Correlation Matrix
        plt.subplot(4, 3, 9)
        top_skills = pd.Series(all_skills).value_counts().head(8).index
        skills_matrix = pd.DataFrame()
        for skill in top_skills:
            skills_matrix[skill] = df['skills'].apply(lambda x: 1 if skill in x else 0)
        
        correlation_matrix = skills_matrix.corr()
        mask = np.triu(np.ones_like(correlation_matrix, dtype=bool))
        sns.heatmap(correlation_matrix, mask=mask, annot=True, cmap='coolwarm', 
                   center=0, square=True, fmt='.2f')
        plt.title('Skills Co-occurrence Matrix', fontsize=14, fontweight='bold')
        
        # 10. Remote Work Distribution
        plt.subplot(4, 3, 10)
        if 'remote_option' in df.columns:
            remote_counts = df['remote_option'].value_counts()
            colors = ['lightcoral', 'lightblue', 'lightgreen']
            wedges, texts, autotexts = plt.pie(remote_counts.values, labels=remote_counts.index, 
                                              autopct='%1.1f%%', colors=colors, startangle=90)
            plt.title('Remote Work Options', fontsize=14, fontweight='bold')
        
        # 11. Top Companies
        plt.subplot(4, 3, 11)
        company_counts = df['company'].value_counts().head(10)
        plt.barh(company_counts.index, company_counts.values, color='gold', edgecolor='black')
        plt.title('Top Hiring Companies', fontsize=14, fontweight='bold')
        plt.xlabel('Number of Job Postings')
        
        # 12. Skills Premium Analysis
        plt.subplot(4, 3, 12)
        skill_premiums = {}
        for skill in skills_freq.head(8).index:
            has_skill = df['skills'].apply(lambda x: skill in x)
            avg_with = df[has_skill]['salary_clean'].mean()
            avg_without = df[~has_skill]['salary_clean'].mean()
            premium = ((avg_with - avg_without) / avg_without) * 100
            skill_premiums[skill] = premium
        
        skills_premium_df = pd.Series(skill_premiums).sort_values(ascending=True)
        colors = ['red' if x < 0 else 'green' for x in skills_premium_df.values]
        bars = plt.barh(skills_premium_df.index, skills_premium_df.values, color=colors)
        plt.title('Salary Premium by Skill (%)', fontsize=14, fontweight='bold')
        plt.xlabel('Salary Premium (%)')
        plt.axvline(x=0, color='black', linestyle='-', alpha=0.3)
        
        for i, bar in enumerate(bars):
            width = bar.get_width()
            plt.text(width + (1 if width >= 0 else -1), bar.get_y() + bar.get_height()/2, 
                    f'{width:.1f}%', ha='left' if width >= 0 else 'right', 
                    va='center', fontweight='bold')
        
        plt.tight_layout()
        plt.savefig('job_market_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        print("Visualizations saved as 'job_market_analysis.png'")
    
    def generate_sql_database(self, db_path: str = 'job_market.db'):
        """Create SQLite database from cleaned data"""
        if self.df_clean is None:
            print("Please run clean_data() first")
            return
        
        print(f"Creating SQLite database: {db_path}")
        
        # Connect to database
        conn = sqlite3.connect(db_path)
        
        # Prepare data for SQL insertion
        df_sql = self.df_clean.copy()
        df_sql['skills_text'] = df_sql['skills'].apply(lambda x: ','.join(x))
        df_sql = df_sql.drop('skills', axis=1)  # Remove list column
        
        # Create table
        df_sql.to_sql('job_postings', conn, if_exists='replace', index=False)
        
        # Create indexes for better query performance
        cursor = conn.cursor()
        indexes = [
            "CREATE INDEX idx_job_title ON job_postings(job_title_standard);",
            "CREATE INDEX idx_location ON job_postings(city, state);",
            "CREATE INDEX idx_salary ON job_postings(salary_clean);",
            "CREATE INDEX idx_company ON job_postings(company);",
            "CREATE INDEX idx_date ON job_postings(date_posted);"
        ]
        
        for index_sql in indexes:
            cursor.execute(index_sql)
        
        conn.commit()
        
        # Generate and execute sample queries
        sample_queries = [
            """
            -- Average salary by job title
            SELECT 
                job_title_standard,
                COUNT(*) as job_count,
                ROUND(AVG(salary_clean), 2) as avg_salary,
                ROUND(MIN(salary_clean), 2) as min_salary,
                ROUND(MAX(salary_clean), 2) as max_salary
            FROM job_postings 
            WHERE salary_clean IS NOT NULL
            GROUP BY job_title_standard
            ORDER BY avg_salary DESC;
            """,
            
            """
            -- Top paying cities
            SELECT 
                city,
                state,
                COUNT(*) as job_count,
                ROUND(AVG(salary_clean), 2) as avg_salary,
                ROUND(AVG(skills_count), 1) as avg_skills_required
            FROM job_postings 
            WHERE salary_clean IS NOT NULL
            GROUP BY city, state
            HAVING job_count >= 10
            ORDER BY avg_salary DESC
            LIMIT 15;
            """,
            
            """
            -- Skills analysis
            SELECT 
                job_title_standard,
                ROUND(AVG(skills_count), 2) as avg_skills_required,
                ROUND(AVG(salary_clean), 2) as avg_salary
            FROM job_postings 
            WHERE salary_clean IS NOT NULL
            GROUP BY job_title_standard
            ORDER BY avg_skills_required DESC;
            """
        ]
        
        print("\nExecuting sample queries:")
        print("=" * 80)
        
        for i, query in enumerate(sample_queries, 1):
            print(f"\nQuery {i}:")
            print("-" * 40)
            result = pd.read_sql_query(query, conn)
            print(result.to_string(index=False))
        
        conn.close()
        print(f"\nDatabase '{db_path}' created successfully!")
        return db_path
    
    def generate_insights_report(self) -> Dict[str, Any]:
        """Generate comprehensive insights and recommendations"""
        if self.df_clean is None:
            print("Please run clean_data() first")
            return {}
        
        df = self.df_clean
        
        # Calculate key insights
        insights = {}
        
        # 1. Salary insights
        top_paying_role = df.groupby('job_title_standard')['salary_clean'].median().idxmax()
        top_salary = df.groupby('job_title_standard')['salary_clean'].median().max()
        avg_salary = df['salary_clean'].mean()
        
        insights['salary'] = {
            'highest_paying_role': top_paying_role,
            'highest_median_salary': top_salary,
            'overall_average': avg_salary,
            'salary_range': (df['salary_clean'].min(), df['salary_clean'].max())
        }
        
        # 2. Skills insights
        all_skills = []
        for skills_list in df['skills']:
            all_skills.extend(skills_list)
        skills_freq = pd.Series(all_skills).value_counts()
        
        # Calculate skill premiums
        skill_premiums = {}
        for skill in skills_freq.head(10).index:
            has_skill = df['skills'].apply(lambda x: skill in x)
            avg_with = df[has_skill]['salary_clean'].mean()
            avg_without = df[~has_skill]['salary_clean'].mean()
            premium = avg_with - avg_without
            skill_premiums[skill] = premium
        
        insights['skills'] = {
            'most_demanded': skills_freq.head(5).to_dict(),
            'highest_premium': max(skill_premiums, key=skill_premiums.get),
            'skill_premiums': skill_premiums
        }
        
        # 3. Geographic insights
        city_stats = df.groupby(['city', 'state']).agg({
            'salary_clean': 'median',
            'job_title_standard': 'count'
        }).reset_index()
        city_stats.columns = ['city', 'state', 'median_salary', 'job_count']
        city_stats = city_stats[city_stats['job_count'] >= 20]
        
        best_paying_city = city_stats.loc[city_stats['median_salary'].idxmax()]
        most_opportunities = city_stats.loc[city_stats['job_count'].idxmax()]
        
        insights['geography'] = {
            'best_paying_city': f"{best_paying_city['city']}, {best_paying_city['state']}",
            'best_paying_salary': best_paying_city['median_salary'],
            'most_opportunities_city': f"{most_opportunities['city']}, {most_opportunities['state']}",
            'most_opportunities_count': most_opportunities['job_count']
        }
        
        # 4. Market trends
        insights['market_trends'] = {
            'total_jobs_analyzed': len(df),
            'unique_companies': df['company'].nunique(),
            'unique_cities': df['city'].nunique(),
            'avg_skills_per_job': df['skills_count'].mean(),
            'job_title_distribution': df['job_title_standard'].value_counts().to_dict()
        }
        
        # Generate recommendations
        recommendations = []
        
        # Salary recommendations
        recommendations.append(f"🎯 Target {top_paying_role} roles for highest earning potential (${top_salary:,.0f} median)")
        
        # Skills recommendations
        top_skill = skills_freq.index[0]
        top_premium_skill = max(skill_premiums, key=skill_premiums.get)
        recommendations.append(f"📚 Learn {top_skill} - most in-demand skill ({skills_freq[top_skill]} mentions)")
        recommendations.append(f"💰 Focus on {top_premium_skill} for salary boost (+${skill_premiums[top_premium_skill]:,.0f})")
        
        # Location recommendations
        recommendations.append(f"🌎 Consider {insights['geography']['best_paying_city']} for highest salaries")
        recommendations.append(f"🏢 Look in {insights['geography']['most_opportunities_city']} for most job opportunities")
        
        # Skills combination recommendations
        high_value_skills = [skill for skill, premium in skill_premiums.items() if premium > 5000]
        if len(high_value_skills) >= 3:
            recommendations.append(f"🔧 Combine these high-value skills: {', '.join(high_value_skills[:3])}")
        
        insights['recommendations'] = recommendations
        
        # Print insights report
        print("\n" + "="*80)
        print("📊 JOB MARKET INSIGHTS REPORT")
        print("="*80)
        
        print(f"\n💰 SALARY INSIGHTS:")
        print(f"   • Highest paying role: {top_paying_role} (${top_salary:,.0f} median)")
        print(f"   • Overall average salary: ${avg_salary:,.0f}")
        print(f"   • Salary range: ${insights['salary']['salary_range'][0]:,.0f} - ${insights['salary']['salary_range'][1]:,.0f}")
        
        print(f"\n🛠️  SKILLS INSIGHTS:")
        print("   • Most in-demand skills:")
        for skill, count in list(skills_freq.head(5).items()):
            percentage = (count / len(df)) * 100
            print(f"     - {skill}: {count} jobs ({percentage:.1f}%)")
        
        print(f"\n   • Highest salary premiums:")
        sorted_premiums = sorted(skill_premiums.items(), key=lambda x: x[1], reverse=True)
        for skill, premium in sorted_premiums[:5]:
            if premium > 0:
                print(f"     - {skill}: +${premium:,.0f}")
        
        print(f"\n🌍 GEOGRAPHIC INSIGHTS:")
        print(f"   • Best paying city: {insights['geography']['best_paying_city']} (${insights['geography']['best_paying_salary']:,.0f} median)")
        print(f"   • Most opportunities: {insights['geography']['most_opportunities_city']} ({insights['geography']['most_opportunities_count']} jobs)")
        
        print(f"\n📈 MARKET OVERVIEW:")
        print(f"   • Total jobs analyzed: {insights['market_trends']['total_jobs_analyzed']:,}")
        print(f"   • Unique companies: {insights['market_trends']['unique_companies']:,}")
        print(f"   • Average skills per job: {insights['market_trends']['avg_skills_per_job']:.1f}")
        
        print(f"\n🎯 KEY RECOMMENDATIONS:")
        for i, rec in enumerate(recommendations, 1):
            print(f"   {i}. {rec}")
        
        print("\n" + "="*80)
        
        return insights

# Main execution function
def main():
    """Main function to run the complete analysis pipeline"""
    print("🚀 Starting Job Market Analysis Pipeline")
    print("="*60)
    
    # Initialize analyzer
    analyzer = JobMarketAnalyzer(data_path='job_descriptions')
    
    # Step 1: Load/Generate data
    print("\n📁 STEP 1: Loading Data")
    analyzer.load_data()
    
    # Step 2: Clean data
    print("\n🧹 STEP 2: Cleaning Data")
    analyzer.clean_data()
    
    # Step 3: Exploratory analysis
    print("\n🔍 STEP 3: Exploratory Analysis")
    analyzer.exploratory_analysis()
    
    # Step 4: Create visualizations
    print("\n📊 STEP 4: Creating Visualizations")
    analyzer.create_visualizations()
    
    # Step 5: Generate SQL database
    print("\n💾 STEP 5: Creating SQL Database")
    analyzer.generate_sql_database()
    
    # Step 6: Generate insights
    print("\n💡 STEP 6: Generating Insights")
    insights = analyzer.generate_insights_report()
    
    # Save cleaned data
    analyzer.df_clean.to_csv('job_postings_clean.csv', index=False)
    print(f"\n✅ Analysis complete! Cleaned data saved to 'job_postings_clean.csv'")
    
    return analyzer, insights

if __name__ == "__main__":
    analyzer, insights = main()
    