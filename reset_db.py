import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

conn = psycopg2.connect(
    host=os.getenv('DB_HOST', 'localhost'),
    database=os.getenv('DB_NAME', 'ai_interview_db'),
    user=os.getenv('DB_USER', 'postgres'),
    password=os.getenv('DB_PASS', 'postgres')
)

with conn.cursor() as cur:
    cur.execute("DROP TABLE IF EXISTS answers CASCADE;")
    cur.execute("DROP TABLE IF EXISTS results CASCADE;")
    cur.execute("DROP TABLE IF EXISTS questions CASCADE;")
    cur.execute("DROP TABLE IF EXISTS levels CASCADE;")
    cur.execute("DROP TABLE IF EXISTS roles CASCADE;")
    # not dropping users so we don't have to register again
    
    with open('database.sql', 'r') as f:
        cur.execute(f.read())
conn.commit()
print("Database schema reset successfully.")
conn.close()

import seed
seed.seed_data()
