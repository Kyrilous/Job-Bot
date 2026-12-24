import os
import requests

webhook = os.environ["DISCORD_WEBHOOK"]



url = "https://api.lever.co/v0/postings/palantir?mode=json"
jobs = requests.get(url, timeout=10).json()

print("Total jobs: ", len(jobs))
print(jobs[0]["text"])
print(jobs[0]["categories"]["location"])
print(jobs[0]["hostedUrl"])

res_jobs = []
for job in jobs:
  title = job["text"]
  location = job["categories"].get("location", "")

  if "software engineer" in title.lower() and "new york" in location.lower():
    print(title, "|", location)
    res_jobs.append(job)

for job in res_jobs:
  title = job["text"]
  location = job["categories"].get("location", "")
  link = job["hostedUrl"]

  job_data = (
    f"JOB FOUND! \n"
    f"Title: {title}\n"
    f"Location: {location}\n"
    f"Link: {link}"
  )
  response = requests.post(webhook, json={"content": job_data}, timeout=10)
  break
