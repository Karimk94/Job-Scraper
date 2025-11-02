import os
import json
import hashlib
from datetime import datetime
import requests
from sentence_transformers import SentenceTransformer, util
from dotenv import load_dotenv
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

# --- Configuration ---
load_dotenv()
PROCESSED_JOBS_FILE = 'processed_jobs.json'
USER_POSITION = os.getenv('USER_POSITION', 'Software Engineer')
SIMILARITY_THRESHOLD = float(os.getenv('SIMILARITY_THRESHOLD', '0.5'))
JSEARCH_API_KEY = os.getenv('JSEARCH_API_KEY')

# --- Helper Functions ---
def load_processed_jobs():
    if not os.path.exists(PROCESSED_JOBS_FILE): return set()
    try:
        with open(PROCESSED_JOBS_FILE, 'r') as f:
            content = f.read().strip()
            if not content: return set()
            data = json.loads(content)
            return set(item.get('hash') for item in data if item.get('hash'))
    except (json.JSONDecodeError, KeyError):
        return set()

def save_processed_jobs(jobs):
    with open(PROCESSED_JOBS_FILE, 'w') as f:
        json.dump(jobs, f, indent=4)

def get_job_hash(job):
    # Use a unique ID from the API to prevent duplicates
    job_string = job.get('job_id')
    return hashlib.md5(job_string.encode()).hexdigest()

# --- NEW API-Based Job Fetching (Jsearch API) ---
def fetch_jobs_from_api():
    print("Fetching job postings from Jsearch API...")
    jobs = []
    if not JSEARCH_API_KEY:
        print("Error: JSEARCH_API_KEY is missing from .env file. Please get your free key from RapidAPI.")
        return jobs

    url = "https://jsearch.p.rapidapi.com/search"
    
    params = {
        "query": f"{USER_POSITION} in Dubai, UAE",
        "page": "1",
        "num_pages": "1",
        "date_posted": "today" # Fetches only new jobs from the last 24 hours
    }
    
    headers = {
        "X-RapidAPI-Key": JSEARCH_API_KEY,
        "X-RapidAPI-Host": "jsearch.p.rapidapi.com"
    }

    try:
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status() # This will raise an error if the status is 4xx or 5xx
        data = response.json()
        
        for result in data.get('data', []):
            jobs.append({
                "job_id": result.get('job_id'), # Use this for a stable hash
                "title": result.get('job_title'),
                "company": result.get('employer_name'),
                "description": result.get('job_description'),
                "url": result.get('job_apply_link'),
                "date_posted": result.get('job_posted_at_datetime_utc')
            })
        print(f"Successfully fetched {len(jobs)} jobs from the API.")
    except requests.exceptions.RequestException as e:
        print(f"An error occurred while fetching jobs from Jsearch API: {e}")
    return jobs

# --- Main Application Logic ---
def semantic_search(jobs, query, threshold):
    print("Performing semantic search...")
    model = SentenceTransformer('all-MiniLM-L6-v2')
    query_embedding = model.encode(query, convert_to_tensor=True)
    job_titles = [job['title'] for job in jobs if job['title']] # Ensure title is not None
    job_embeddings = model.encode(job_titles, convert_to_tensor=True)
    cosine_scores = util.pytorch_cos_sim(query_embedding, job_embeddings)
    
    relevant_jobs = []
    job_index = 0
    for i in range(len(jobs)):
        if jobs[i]['title']:
            score = cosine_scores[0][job_index]
            if score >= threshold:
                jobs[i]['similarity_score'] = float(score)
                relevant_jobs.append(jobs[i])
            job_index += 1
            
    print(f"Found {len(relevant_jobs)} relevant jobs with a similarity score of {threshold} or higher.")
    return relevant_jobs

def send_email_report(jobs, recipient_emails, smtp_config):
    print("Preparing to send email report...")
    
    def create_jobs_html(jobs):
        if not jobs: return "<p>No new relevant job openings found.</p>"
        html = ""
        for job in jobs:
            html += f"""
            <div class.job-card">
                <h3>{job['title']} at {job['company']}</h3>
                <p>Similarity Score: {job['similarity_score']:.2f}</p>
                <p>{job['description']}</p>
                <a href="{job['url']}">Apply here</a>
            </div>
            """
        return html

    jobs_html = create_jobs_html(jobs)
    
    html_template = f"""
    <!DOCTYPE html><html><head><style>
    body {{ font-family: sans-serif; }}
    .job-card {{ border: 1px solid #ccc; border-radius: 5px; padding: 15px; margin-bottom: 15px; }}
    </style></head><body>
    <h1>Daily Job Openings Report</h1>
    {jobs_html}
    </body></html>
    """
    msg = MIMEMultipart('alternative')
    msg['Subject'] = f"Daily Job Report - {datetime.now().strftime('%Y-%m-%d')}"
    msg['From'] = smtp_config['user']
    msg['To'] = ", ".join(recipient_emails)
    msg.attach(MIMEText(html_template, 'html'))

    try:
        with smtplib.SMTP_SSL(smtp_config['host'], smtp_config['port']) as server:
            server.login(smtp_config['user'], smtp_config['password'])
            server.send_message(msg)
        print("Email report sent successfully!")
    except Exception as e:
        print(f"Failed to send email: {e}")

def main():
    smtp_config = {
        'host': os.getenv('SMTP_HOST'),
        'port': int(os.getenv('SMTP_PORT', 465)),
        'user': os.getenv('SMTP_USER'),
        'password': os.getenv('EMAIL_PASSWORD')
    }
    recipient_emails = os.getenv('RECIPIENT_EMAILS', "").split(',')
    if not all(smtp_config.values()) or not recipient_emails:
        print("Error: Missing one or more required environment variables for email.")
        return

    processed_job_hashes = load_processed_jobs()
    
    all_jobs = fetch_jobs_from_api()
    
    if not all_jobs:
        print("No jobs were fetched from the API. Check your API keys and network connection.")
        return

    new_jobs = []
    for job in all_jobs:
        job['hash'] = get_job_hash(job)
        if job['hash'] not in processed_job_hashes:
            new_jobs.append(job)

    if not new_jobs:
        print("No new jobs to analyze.")
        return

    print(f"Found {len(new_jobs)} new jobs to analyze.")
    relevant_jobs = semantic_search(new_jobs, USER_POSITION, SIMILARITY_THRESHOLD)
    
    if relevant_jobs:
        send_email_report(relevant_jobs, recipient_emails, smtp_config)
        
        processed_jobs_list = []
        if os.path.exists(PROCESSED_JOBS_FILE):
            try:
                with open(PROCESSED_JOBS_FILE, 'r') as f:
                    content = f.read().strip()
                    if content:
                        processed_jobs_list = json.loads(content)
            except (json.JSONDecodeError, FileNotFoundError):
                processed_jobs_list = []
        
        processed_jobs_list.extend(relevant_jobs)
        save_processed_jobs(processed_jobs_list)
    else:
        print("No new relevant jobs found to email.")

if __name__ == '__main__':
    print("--- Starting Dubai Job Scraper ---")
    main()
    print("--- Script finished. ---")