import pandas as pd
from sqlalchemy import create_engine

engine = create_engine('sqlite:///job_market.db')

# Export views to CSVs
views = ['vw_salary_analysis', 'vw_skills_matrix', 'vw_geographic_summary']

for view in views:
    df = pd.read_sql(f"SELECT * FROM {view}", engine)
    df.to_csv(f"{view}.csv", index=False)
    print(f"✅ Exported {view}.csv")
