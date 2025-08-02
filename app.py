import streamlit as st
import requests

st.set_page_config(page_title="PDF Q&A", layout="centered")
st.title("📄 PDF QA System")

# Upload PDF
pdf_file = st.file_uploader("Upload PDF", type=["pdf"])

if pdf_file:
    st.success("✅ PDF uploaded. Click below to extract text.")

    if st.button("Extract Text"):
        response = requests.post("http://localhost:8000/upload-pdf/", files={"file": pdf_file})

        if response.status_code == 200:
            extracted_text = response.json()["text"]
            cleaned_text = extracted_text.replace('\n\n', '\n').strip()
            st.session_state["extracted_text"] = cleaned_text
            st.text_area("Extracted Text", cleaned_text, height=250, key="text_display")
        else:
            st.error("❌ Failed to extract text.")

# ✅ Section-based quiz generation (after text is extracted)
if "extracted_text" in st.session_state:
    full_text = st.session_state["extracted_text"]

    st.subheader("Generate Query from Selected Section")

    section_titles = [
        "INTRODUCTION TO DBMS",
        "DBMS ARCHITECTURE",
        "DATA MODELS",
        "ER MODEL",
        "RELATIONAL MODEL",
        "SQL BASICS",
        "NORMALIZATION",
        "TRANSACTION MANAGEMENT",
        "INDEXING & FILE ORGANIZATION",
        "PL/SQL BASICS"
    ]

    selected_section = st.selectbox("Choose a topic from the study material:", section_titles)

    # Extract section text using next heading logic
    start_index = full_text.find(selected_section)
    if start_index == -1:
        st.error("❌ Selected section not found in text.")
    else:
        current_index = section_titles.index(selected_section)
        next_section = section_titles[current_index + 1] if current_index + 1 < len(section_titles) else None

        # Find end of current section
        if next_section:
            end_index = full_text.find(next_section)
        else:
            end_index = len(full_text)

        section_text = full_text[start_index:end_index].strip()

        st.text_area("📘 Selected Section Content", section_text, height=250)

        if st.button("Check Your Knowledge"):
            payload = {"text": section_text}
            response = requests.post("http://localhost:8000/generate-quiz/", json=payload)

            if response.status_code == 200:
                st.text_area("📝 Query Generated", response.json()["quiz"], height=300)
            else:
                st.error("❌ Could not generate quiz.")

# ✅ New: Explain Like I'm 5
st.subheader("🧠 Simplified Version")

eli5_input = st.text_area("Enter a concept or topic you want simplified:")

if st.button("Explain Simply"):
    if eli5_input.strip():
        payload = {"text": eli5_input}
        response = requests.post("http://localhost:8000/explain/", json=payload)

        if response.status_code == 200:
            st.text_area("🧒 Simple Explanation", response.json()["explanation"], height=200)
        else:
            st.error("❌ Could not generate explanation.")
