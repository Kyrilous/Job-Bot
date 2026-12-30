from dotenv import load_dotenv
import os
import psycopg

dotenv_path = os.path.join(os.path.dirname(__file__), '.env')
load_dotenv(dotenv_path)
database_url = os.environ['DATABASE_URL']

psycopg.connect(database_url)
