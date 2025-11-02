# AI-Powered Dubai Job Scraper (API Edition)

This Python application uses the Adzuna Job Search API to find new job postings from thousands of sources in Dubai. It is a completely free, fast, and reliable solution that works just like the API-powered financial project you provided.

## Why This Method Works
This script **uses an API**, just like your financial project uses the `NewsAPI`. This is the correct, stable way to get data. It avoids all the errors from web scraping (like timeouts, CAPTCHAs, and code changes) because the API is designed to provide this information.

## Features
-   **API-Powered:** Uses the official Adzuna API to get a comprehensive list of job openings.
-   **Wide Search:** Aggregates jobs from thousands of sources, including major companies like Microsoft and Oracle.
-   **Fast and Simple:** No complex web scraping or browser automation is needed. The script is faster and error-free.
-   **Semantic Search:** Finds jobs similar to a user-defined position and similarity threshold.
-   **Prevents Duplicates:** Tracks processed jobs to ensure you only see new listings.
-   **Email Reports:** Sends a daily email with newly found, relevant job openings.

## Setup and Installation

### Step 1: Get Your Free Adzuna API Keys
The Adzuna API is **free for personal use**, just like the NewsAPI.
1.  Go to the Adzuna Developer website: **[https://developer.adzuna.com/](https://developer.adzuna.com/)**
2.  Click "Register" and sign up for a free developer account.
3.  Check your email. You will receive an **Application ID** and an **Application Key**.

### Step 2: Configure the Project
1.  Place all the project files in a single folder.
2.  Open the `.env` file with a text editor.
3.  Set your desired `USER_POSITION`, `SIMILARITY_THRESHOLD`, and your email details.
4.  Paste your Adzuna **Application ID** and **Application Key** into the `ADZUNA_APP_ID` and `ADZUNA_APP_KEY` fields.

### Step 3: Install Dependencies
-   Run `pip install -r requirements.txt` or double-click the `install.bat` file.

## Usage

Double-click the `run.bat` file to run the script manually.