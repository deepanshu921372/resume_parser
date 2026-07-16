# Take resume in pdf or word
## # Hr will give you a list or things like skills, experience. projects
## # extract these from resume
# match against the hr list
# generate a percentage of matching or not

import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq
import pypdf
import docx
from pydantic import BaseModel
import json

load_dotenv()

my_api_key=os.getenv("GROQ_API_KEY")

if not my_api_key:
    raise ValueError("GROQ_API_KEY is not set")

client=Groq(api_key=my_api_key)

def read_job_description(file_path):
    reader = pypdf.PdfReader(file_path)
    
    full_text = []
    for page in reader.pages:
        text = page.extract_text()
        if text:
            full_text.append(text)
            
    return "\n".join(full_text)

pdf_content = read_job_description("assets/job_description/Backend_Engineer_JD.pdf")
# print(pdf_content)


def read_resume_pdf(file_path):
    reader = pypdf.PdfReader(file_path)
    
    full_text = []
    for page in reader.pages:
        text = page.extract_text()
        if text:
            full_text.append(text)
            
    return "\n".join(full_text)

def read_resume_word(file_path):
    doc = docx.Document(file_path)
    
    full_text = []
    for paragraph in doc.paragraphs:
        if paragraph.text:
            full_text.append(paragraph.text)
            
    return "\n".join(full_text)

pdfOrDoc = input("Enter your choice (pdf/docx): ")

resumeContent = None
if(pdfOrDoc.lower() == "pdf"):
    # print("Using pdf!!!!")
    pdf_content = read_resume_pdf("assets/resumes/Aarav_Mehta.pdf")
    resumeContent = pdf_content
    # print(pdf_content)
else:
    # print("Using word!!!!")
    word_content = read_resume_word("assets/resumes/Aarav_Mehta.docx")
    resumeContent = word_content
    # print(word_content)
    
# print(f"resumeContent: {resumeContent}")

model="llama-3.3-70b-versatile"
role="user"

class ResumeInfo(BaseModel):
    name: str
    about: str
    yearOfExperience: int
    email: str
    phone: str
    skills: list[str]
    education: list[str]
    projects: list[str]

class JobDescriptionInfo(BaseModel):
    role: str
    required_skills: list[str]
    preffered_skills: list[str]
    minYearOfExperience: int
    educational_requirements: str
    responsibilities: str


resumeSchema = ResumeInfo.model_json_schema()
jobDescriptionSchema = JobDescriptionInfo.model_json_schema()

response_format = {
    "type": "json_object"
}

resume_system_prompt = f"""
Extract the personal and professional information from the resume strictly based on this schema and give me a JSON output.
{resumeSchema}
"""
job_description_prompt = f"""
Extract the professional information from the job description strictly based on this schema and give me a JSON output.
{jobDescriptionSchema}
"""

resume_message_system = {
    "role": "system",
    "content": resume_system_prompt
}
job_description_message_system = {
    "role": "system",
    "content": job_description_prompt
}

resume_user_prompt = f"""
This is a resume. Please extract the information according to the schema.
{resumeContent}
"""
job_description_user_prompt = f"""
This is a job description. Please extract the information according to the schema.
{pdf_content}
"""

resume_message = {
    "role": role,
    "content": resume_user_prompt
}
job_description_message = {
    "role": role,
    "content": job_description_user_prompt
}

resume_messages = [resume_message_system, resume_message]
job_description_messages = [job_description_message_system, job_description_message]

resume_response = client.chat.completions.create(
    model=model,
    messages=resume_messages,
    response_format=response_format
)
job_description_response = client.chat.completions.create(
    model=model,
    messages=job_description_messages,
    response_format=response_format
)

resume_answer = resume_response.choices[0].message.content
job_description_answer = job_description_response.choices[0].message.content
# print("Extracted JSON from resume:", resume_answer)
# print("Extracted JSON from job description:", job_description_answer)


resume_raw_json = resume_answer
resume_data_file = json.loads(resume_raw_json)
resume_info = ResumeInfo(**resume_data_file)

print(resume_info.name)
print(resume_info.about)
print(resume_info.yearOfExperience)
print(resume_info.email)
print(resume_info.phone)
print(resume_info.skills)
print(resume_info.education)
print(resume_info.projects)

job_description_raw_json = job_description_answer
job_description_data_file = json.loads(job_description_raw_json)
job_description_info = JobDescriptionInfo(**job_description_data_file)

print(job_description_info.role)
print(job_description_info.required_skills)
print(job_description_info.preffered_skills)
print(job_description_info.minYearOfExperience)
print(job_description_info.educational_requirements)
print(job_description_info.responsibilities)



matching_prompt = f"""
Match the given resume data with the given job description data.
{job_description_info,resume_info}
"""
matching_system_message =  {
    "role": "system",
    "content": matching_prompt
}

percentage = 0
matching_user_prompt = f"""
According to the matching of job description and resume content give exactly a percentage value out of 100 based on the matching in score and a reason description in 1 line.
{percentage}
"""

matching_user_message = {
    "role": role,
    "content": matching_user_prompt
}

matching_messages = [matching_system_message, matching_user_message]
matching_response = client.chat.completions.create(
    model=model,
    messages=matching_messages,
    temperature=0
)

matching_answer = matching_response.choices[0].message.content
print("Score:", matching_answer)