from transformers import pipeline
from pydantic import BaseModel
from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
import shutil
import os
from pdf_text_extractor import extract_text_pdfplumber

app = FastAPI()

# Allow Streamlit (frontend) to access FastAPI (backend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Or ["http://localhost:8501"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health check endpoint
@app.get("/")
def home():
    return {"message": "Backend is working!"}

# Load models once at startup
quiz_generator = pipeline("text2text-generation", model="google/flan-t5-large")

# ================================
# Endpoint: Upload and extract text from PDF
# ================================
@app.post("/upload-pdf/")
async def upload_pdf(file: UploadFile = File(...)):
    print(f"📁 Got file: {file.filename}")

    temp_path = f"temp_{file.filename}"
    with open(temp_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    print(f"✅ File saved as {temp_path}")

    try:
        extracted_text = extract_text_pdfplumber(temp_path)
        print("📝 Extracted text preview:\n", extracted_text[:500])

        if not extracted_text.strip():
            return {"error": "No text extracted. Is your PDF scanned or empty?"}

        # Optional: Clean extracted text before returning
        cleaned_text = extracted_text.replace('\n\n', '\n').strip()
        return {"text": cleaned_text}
    finally:
        os.remove(temp_path)

# ================================
# Function: Generate quiz
# ================================
def generate_quiz(text):
    text = text.replace('\n\n', '\n').strip()

    prompt = (
        "Generate exactly 5 multiple-choice questions (MCQs) from the following DBMS content.\n"
        "Each question must have 4 options (A, B, C, D), and specify the correct answer at the end.\n\n"
        f"{text}\n\n"
        "Format:\n"
        "Q1. Question?\nA. Option A\nB. Option B\nC. Option C\nD. Option D\nAnswer: B\n\n"
        "Q2. ..."
    )

    result = quiz_generator(prompt, max_length=768)[0]["generated_text"]
    return result

# ================================
# Function: Explain like I'm 5
# ================================
def explain_like_5(text):
    prompt = f"Explain this like I'm 5: {text}"
    result = quiz_generator(prompt, max_length=100)[0]["generated_text"]
    return result

# Input format for both endpoints
class TextInput(BaseModel):
    text: str

# ================================
# Endpoint: Generate quiz
# ================================
@app.post("/generate-quiz/")
async def generate_quiz_api(input: TextInput):
    quiz = generate_quiz(input.text)
    return {"quiz": quiz}

# ================================
# Endpoint: Explain Like I'm 5
# ================================
@app.post("/explain/")
async def explain_api(input: TextInput):
    explanation = explain_like_5(input.text)
    return {"explanation": explanation}
