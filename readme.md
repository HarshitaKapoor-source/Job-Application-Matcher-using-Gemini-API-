# Job Application Matcher using Gemini API

## Project Overview

This project is a Job Application Matcher that compares a candidate's skills with different job descriptions.

It uses the Google Gemini API to analyse job postings, identify required skills, compare them with the candidate's skills, calculate a match percentage and identify missing skills.

The final results are saved in an Excel report.

## Features

- Read multiple job descriptions from a text file.
- Identify required skills for each job.
- Compare job requirements with candidate skills.
- Calculate job match percentage.
- Identify missing skills.
- Save results in an Excel file.
- Sort job opportunities based on match percentage.
- Use Gemini function calling to perform tasks.

## Technologies Used

- Python
- Google Gemini API
- Google GenAI SDK
- Pandas
- OpenPyXL
- JSON

## How It Works

1. **Read Job Descriptions:** The program reads job postings from `jobs.txt`.
2. **Skill Analysis:** Gemini analyses each job description and identifies the required skills.
3. **Skill Comparison:** The required skills are compared with the candidate's existing skills.
4. **Match Percentage:** A percentage is calculated based on the matching skills.
5. **Missing Skills:** Skills not present in the candidate's profile are identified.
6. **Excel Report:** The results are saved in `report.xlsx`, sorted by match percentage.

## Project Structure

```text
Job_Application_Matcher/
│
├── job_agent.py
├── jobs.txt
├── requirements.txt
├── README.md
└── report.xlsx
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Job_Application_Matcher
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

### 3. Activate the Environment

For Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Set Gemini API Key

Get your API key from [Google AI Studio](https://aistudio.google.com/apikey).

For Windows PowerShell:

```powershell
$env:GEMINI_API_KEY="YOUR_API_KEY"
```

### 6. Add Job Descriptions

Add job postings to `jobs.txt`.

Separate each job posting using:

```text
=====
```

### 7. Run the Project

```bash
python job_agent.py
```

The Excel report will be generated as `report.xlsx`.

## Learning Outcomes

- Working with the Google Gemini API.
- Understanding function calling in Generative AI.
- Reading and processing text files using Python.
- Analysing job descriptions.
- Comparing skills using AI.
- Working with Pandas and Excel files.
- Handling API responses and structured data.

## Limitations

- Skill matching depends on the information provided in job descriptions and the candidate's skill profile.
- Match percentages are estimates, not actual hiring probabilities.
- Results depend on the quality of Gemini's analysis.
- API usage is subject to Google's model availability and usage limits.

## Future Improvements

- Add a user interface using Streamlit.
- Support PDF resume uploads.
- Allow users to update their skills.
- Add more detailed job recommendations.
- Compare multiple resumes with job descriptions.

## Author

Harshita Kapoor