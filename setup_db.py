from dotenv import load_dotenv
import os
import psycopg

dotenv_path = os.path.join(os.path.dirname(__file__), '.env')
load_dotenv(dotenv_path)
database_url = os.environ['DATABASE_URL']

with psycopg.connect(database_url) as conn:
    conn.execute(
    '''
    CREATE TABLE IF NOT EXISTS jobs (
    job_id TEXT PRIMARY KEY,
    job_company TEXT,
    job_title TEXT,
    job_location TEXT,
    job_link TEXT,
    sent_at TIMESTAMPTZ DEFAULT now()
    ); '''
    )


