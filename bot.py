import os
import requests
from dotenv import load_dotenv
import psycopg

dotenv_path = os.path.join(os.path.dirname(__file__), '.env')
load_dotenv(dotenv_path)
webhook = os.environ["DISCORD_WEBHOOK"]

database_url = os.environ['DATABASE_URL']
with psycopg.connect(database_url) as conn:
  jobs_ids = conn.execute(''' SELECT job_id FROM jobs ''')
  jobs_ids = jobs_ids.fetchall()
print(jobs_ids)

sent_ids = set()
for row in jobs_ids:
  sent_ids.add(row[0])


jobs = []
skip = 0
while True:
  url = f"https://api.lever.co/v0/postings/palantir?mode=json&limit=100&skip={skip}"
  curr_jobs = requests.get(url, timeout=30).json()
  print(f"Curr jobs found = {len(curr_jobs)}")
  jobs.extend(curr_jobs)
  print(f"Skip = {skip}")
  skip += 100
  if len(curr_jobs) < 100:
    break

print(f" Total jobs found: {len(jobs)}")

# print("Total jobs: ", len(jobs))
# print(jobs[0]["text"])
# print(jobs[0]["categories"]["location"])
# print(jobs[0]["hostedUrl"])

found_jobs = []
for job in jobs:
  title = job["text"]
  location = job["categories"].get("location", "")

  if "software engineer" in title.lower() and "new york" in location.lower() and job['id'] not in sent_ids:
    # print(title, "|", location)
    found_jobs.append(job)

res_jobs = []
for job in found_jobs:
  title = job["text"]
  location = job["categories"].get("location", "")
  link = job["hostedUrl"]

  job_data = (
    f"Title: {title}\t"
    f"Location: {location}\t"
    f"Link: {link}"
  )
  res_jobs.append(job_data)
  # print(res_jobs)

print(f"Num related jobs found: {len(res_jobs)}")
if len(res_jobs) == 0:
  response = requests.post(webhook, json={"content": "No new applicable jobs postings found for this cycle"}, timeout=10)
  print("Sent no new jobs found message.")


# Each message can send at most 6 jobs, this helps prevent running into discords char limit issue.
else:
  buffer = []
  buffer_size = 6 ## Should end up with 6 jobs per message
  start = 0
  end = buffer_size
  response = requests.post(webhook, json={"content": "💻JOB(S) FOUND!💻"}, timeout=10)

  while start < len(res_jobs):
    buffer = res_jobs[start:end]
    res = "\n\n".join(buffer)
    response = requests.post(webhook, json={"content": res}, timeout=10)

    if response.status_code == 204:
      print("Sent new job batch to discord.")
      with psycopg.connect(database_url) as conn:
        for job in found_jobs[start:end]:
          title = job["text"]
          location = job["categories"].get("location", "")
          id = job["id"]
          link = job["hostedUrl"]
          conn.execute(
            '''
            INSERT INTO jobs (job_company, job_title, job_location, job_id, job_link) VALUES (%s, %s, %s, %s, %s)
            ''', ("palantir", title, location, id, link)
            
          )





    start = end
    end = end + buffer_size

    print(f"Response length: {len(res)}")
    print(response.status_code)

