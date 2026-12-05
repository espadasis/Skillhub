import csv, io, re
from pathlib import Path
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
import pdfplumber
import docx

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"],
                   allow_methods=["*"], allow_headers=["*"])

# load skills from data/skills.csv
SKILLS = {}
csv_path = Path(__file__).parent.parent / "data" / "skills.csv"
with open(csv_path, encoding="utf-8") as f:
    for row in csv.DictReader(f):
        SKILLS[row["skill"]] = row["aliases"].split("|")

# get text from the uploaded file
def read_text(filename, data):
    if filename.endswith(".pdf"):
        with pdfplumber.open(io.BytesIO(data)) as pdf:
            return " ".join(page.extract_text() or "" for page in pdf.pages)
    if filename.endswith(".docx"):
        d = docx.Document(io.BytesIO(data))
        return " ".join(p.text for p in d.paragraphs)
    return data.decode("utf-8", errors="ignore")

# find skills in the text
def find_skills(text):
    text = text.lower()
    found = []
    for skill, aliases in SKILLS.items():
        for word in aliases:
            if re.search(r"\b" + re.escape(word) + r"\b", text):
                found.append(skill)
                break
    return found

@app.get("/")
def home():
    return {"message": "SkillMatch API is running"}

@app.post("/parse")
async def parse_resume(file: UploadFile = File(...)):
    data = await file.read()
    text = read_text(file.filename.lower(), data)
    return {"file": file.filename, "skills": find_skills(text)}