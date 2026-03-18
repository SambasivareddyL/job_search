# resume_tailor.py — Uses free Gemini API to score and tailor resume

import google.generativeai as genai
from config import GEMINI_API_KEY, MY_RESUME, MY_PROFILE

genai.configure(api_key=GEMINI_API_KEY)
DEFAULT_GEMINI_MODEL = "gemini-2.5-flash"
model = genai.GenerativeModel(DEFAULT_GEMINI_MODEL)

def _extract_text(response):
    if hasattr(response, "text") and response.text:
        return response.text.strip()
    if hasattr(response, "candidates") and response.candidates:
        parts = getattr(response.candidates[0].content, "parts", [])
        if parts:
            return "".join(getattr(p, "text", "") for p in parts if hasattr(p, "text"))
    return ""

def score_job(job_title, job_description):
    """Score how well Sambasiva's profile matches a job (0-100)."""
    try:
        prompt = f"""
You are a technical recruiter. Score how well this candidate matches the job from 0 to 100.
Reply with ONLY a number, nothing else.

CANDIDATE RESUME:
{MY_RESUME}

JOB TITLE: {job_title}
JOB DESCRIPTION: {job_description}

Score (0-100):"""

        response = model.generate_content(prompt)
        score_text = _extract_text(response)
        score = int(''.join(filter(str.isdigit, score_text))[:3] or 0)
        return min(max(score, 0), 100)
    except Exception as e:
        print(f"   ⚠️  Scoring error: {e}")
        return 50

def tailor_resume(job_title, job_description):
    """Tailor Sambasiva's resume for a specific job."""
    try:
        prompt = f"""
You are an expert resume writer. Tailor the resume below specifically for the job description.

Rules:
- Keep all facts truthful — do NOT invent experience
- Reorder bullet points to highlight most relevant experience first
- Add relevant keywords from the job description naturally
- Emphasize Walmart experience (chatbot for Retail Link) if relevant
- Emphasize GCP certifications if relevant
- Keep the same format and structure
- Return ONLY the tailored resume text, nothing else

JOB TITLE: {job_title}
JOB DESCRIPTION: {job_description}

ORIGINAL RESUME:
{MY_RESUME}

TAILORED RESUME:"""

        response = model.generate_content(prompt)
        return _extract_text(response)
    except Exception as e:
        print(f"   ⚠️  Tailoring error: {e}")
        return MY_RESUME  # Fall back to original resume

def generate_cover_letter(job_title, company, job_description):
    """Generate a personalized cover letter."""
    try:
        prompt = f"""
Write a concise, professional cover letter for this job application.

Candidate: Sambasiva Reddy Lakkireddy
Email: sambasiva.reddy24@gmail.com
Key highlights:
- 8 years of Data Engineering experience
- Google Cloud Certified (Data Engineer + Cloud Architect)
- Previously worked at Walmart (built ML chatbot for Retail Link via TCS)
- Currently Senior Data Engineer at CVS Health

Job: {job_title} at {company}
Job Description: {job_description}

Write a 3-paragraph cover letter that:
1. Opens with enthusiasm and the specific role
2. Highlights 2-3 most relevant experiences (mention Walmart experience if applicable)
3. Closes with a call to action

Return ONLY the cover letter text."""

        response = model.generate_content(prompt)
        return _extract_text(response)
    except Exception as e:
        print(f"   ⚠️  Cover letter error: {e}")
        return ""

def save_resume_to_file(content, job_id):
    """Save tailored resume as a text file."""
    filename = f"resumes/resume_{job_id}.txt"
    with open(filename, "w") as f:
        f.write(content)
    return filename
