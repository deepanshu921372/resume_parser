import os
from pathlib import Path
import time
from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel

load_dotenv()
my_api_key = os.getenv("GROQ_API_KEY")

if not my_api_key:
    raise ValueError("Api key is not set!!!")

client = Groq(api_key=my_api_key)
model = "llama-3.3-70b-versatile"
# model = "openai/gpt-oss-120b"

job_description="""
Software Development Engineer (SDE)

We are looking for a motivated and detail-oriented Software Development Engineer (SDE) to join our engineering team. The ideal candidate is passionate about building reliable, scalable, and high-performance software solutions while collaborating with cross-functional teams to deliver exceptional user experiences. This role involves designing, developing, testing, and maintaining software applications that meet business requirements and engineering standards.

The successful candidate should have strong programming skills in one or more languages such as Java, Python, C++, or JavaScript, along with a solid understanding of data structures, algorithms, object-oriented programming, database management, RESTful APIs, and version control systems like Git. Experience in software development, debugging, testing, and writing clean, maintainable code is essential. Familiarity with modern web frameworks, cloud platforms, containerization technologies, CI/CD pipelines, and system design principles will be considered an advantage.

Candidates should possess at least 2 years of professional software development experience in building and maintaining production-grade applications. A Bachelor's degree in Computer Science, Software Engineering, Information Technology, or a related technical discipline is preferred, although candidates with equivalent practical experience and demonstrated technical expertise are also encouraged to apply.

As a Software Development Engineer, you will work closely with product managers, designers, and fellow engineers to analyze requirements, develop scalable software solutions, implement new features, optimize application performance, troubleshoot production issues, participate in code reviews, write automated tests, and contribute to continuous improvement of development processes. You will also be expected to stay up to date with emerging technologies and engineering best practices while actively contributing to a collaborative and innovative development environment.
"""

class JobD(BaseModel):
    role: str
    required_skills: list[str]
    preferred_skills: list[str]
    minimum_experience: float | None
    education_requirements: list[str]
    responsibilities: list[str]

jobd_schema = JobD.model_json_schema()

system_prompt=f"""
You are an expert HR assistant.
Your job is to analyze job description and extract structured information from them.
Return ONLY valid JSON matching this schema:
{jobd_schema}
IMPORTANT:
Do NOT rturn the schema itself.
Do NOT return the fields like "properties", "title", or "type".
Fill the schema with actual information extracted from the job description.

If minimum experience s not mentione, return null.
If information for a list is missing, return an empty list.
Do not invent information.
"""

user_prompt=f"""
Analyze the following  job descripton:
{job_description}
"""

message_system = {
    "role": "system",
    "content": system_prompt
}
message_user = {
    "role": "user",
    "content": user_prompt
}

response_format = {
    "type": "json_object"
}

messages = [message_system, message_user]

response=client.chat.completions.create(model=model, messages=messages, response_format=response_format)

answer = response.choices[0].message.content
raw_json=answer
# print(raw_json)

import json
job_data=json.loads(raw_json)

job = JobD(**job_data)

# print(job.minimum_experience)
# print(job.education_requirements)


class MatchDetails(BaseModel):                                                                                                                                                                                         
    candidate_name: str | None = None                                                                                                                                                                                
    matching_skills: list[str] = []
    missing_skills: list[str] = []                                                                                                                                                                                     
    experience_requirement_met: bool | None = None
    verdict: str | None = None                                                                                                                                                                                         
                                                                                                                                                                                                                    
class MatchResult(BaseModel):
    score: float
    details: MatchDetails

class Experience(BaseModel):
    company: str | None = None
    role: str | None = None
    duration: str | None = None
    description: str | None = None
    skills_used: list[str] = []

class Resume(BaseModel):
    name: str | None = None
    email: str | None = None
    phone: str | None = None

    total_experience_years: float | None = None

    skills: list[str] = []
    experience: list[Experience] = []
    education: list[str] = []
    projects: list[str] = []
    certifications: list[str] = []

resume_schema = Resume.model_json_schema()

def final_score(job, resume):
    match_schema = MatchResult.model_json_schema()
    prompt=f"""
    You are an HR recruiter.
    Compare the candidate's resume with the job description.
    JOB DESCRIPTION: {job.model_dump_json(indent=2)}
    CANDIDATE RESUME: {resume.model_dump_json(indent=2)}

    Return JSON matching this schema: {match_schema}

    Give me:
    1. Candidate name
    2. Matching Skills
    3. Missing important skills
    4. Whether experience requirement is met
    5. Overall match percentage from 0 to 100
    6. A short final verdict
    Keep the response concise and easy to read.
    """

    message={
        "role": "user",
        "content": prompt
    }
    messages=[message]
    response_format={
        "type": "json_object"
    }
    response = client.chat.completions.create(model=model, messages=messages, response_format=response_format)
    data=json.loads(response.choices[0].message.content)
    return MatchResult(**data)

def parse_resume(resume_text):
    system_prompt=f"""
    You are an expert resume parser.

    Extract information from the resume based on its meaning, not only based on exact section headings.
    Different resumes may use different headings.
    For example:
    - Experience
    - Professional Experience
    - Work History
    - Employement
    - Internships

    These may all contain relevant experience.
    Skills may also appear in the skills section, work experience, internships or projects.
    Return ONLY valid JSON matching this schema: {resume_schema}

    Important rules:
    1. Do not invent informaiton.
    2. If a value is not available, return null.
    3. If a list has no information, return an empty list.
    4. Include interships inside experiences.
    5. Extract skills mentioned across the entire resume.
    """

    user_prompt = f"""
    Parse the following resume: {resume_text}
    """

    message_system={
        "role": "system",
        "content": system_prompt
    }
    message_user={
        "role": "user",
        "content": user_prompt
    }
    messages=[message_system, message_user]
    response_format={
        "type": "json_object"
    }
    response = client.chat.completions.create(model=model, messages=messages, response_format=response_format)
    raw_output = response.choices[0].message.content
    data = json.loads(raw_output)
    resume = Resume(**data)
    return resume

from pypdf import PdfReader
from docx import Document
from rich.console import Console
from rich.progress import Progress, BarColumn, TextColumn, TaskProgressColumn

console = Console()

def read_pdf(file_path):
    reader = PdfReader(file_path)
    text=""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    return text


def read_docx(file_path):
    document = Document(file_path)
    
    text=""
    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            text += paragraph.text + "\n"
            
    # for table in document.table:
    #     for row in table.rows:
    #         for cell in row.cells:
    #             if cell.text.strip():
    #                 text += cell.text + "\n"
    return text

def read_resume(file_path):
    if file_path.suffix.lower() == ".pdf":
        return read_pdf(file_path)
    elif file_path.suffix.lower() == ".docx":
        return read_docx(file_path)
    else:
        return None


resume_folder = Path("assets/resumes")
all_results = []
for file_path in resume_folder.iterdir():
    if file_path.suffix.lower() not in [".pdf", ".docx"]:
        continue
    console.print(f"\n[bold cyan]Processing:[/bold cyan] {file_path.name}")

    with Progress(
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        console=console,
        transient=True,
    ) as progress:
        task = progress.add_task("Starting...", total=100)

        progress.update(task, description="Reading resume file", completed=0)
        resume_text = read_resume(file_path)
        progress.update(task, completed=25)

        progress.update(task, description="Parsing resume with LLM")
        parsed_resume = parse_resume(resume_text)
        time.sleep(5)
        progress.update(task, completed=50)

        progress.update(task, description="Scoring against JD")
        result = final_score(job, parsed_resume)
        time.sleep(5)
        progress.update(task, completed=100, description="Done")

    console.print(f"[bold green]Score:[/bold green]", result.score)
    print("Name:", result.details.candidate_name)
    print("Matching Skills:", result.details.matching_skills)
    print("Missing Skills:", result.details.missing_skills)
    print("Experience Met:", result.details.experience_requirement_met)
    print("Verdict:", result.details.verdict)
    all_results.append({
        "name": parsed_resume.name,
        "score": result.score,
        "details": result.details
    })
all_results.sort(
    key=lambda candidate: candidate["score"],
    reverse=True
)

top_2 = all_results[:2]
worst_2 = all_results[-2:]

print("\n=== TOP 2 CANDIDATES ===")
for c in top_2:
    print(f"{c['name']} - {c['score']}")

print("\n=== WORST 2 CANDIDATES ===")
for c in worst_2:
    print(f"{c['name']} - {c['score']}")