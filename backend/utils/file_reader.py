import os
import pdfplumber
from docx import Document
from PIL import Image
import pytesseract

def read_resume(file_path):
    """
    Extracts clean text from a resume file (PDF, DOCX, PNG, JPG, JPEG).
    Automatically falls back to OCR for scanned or image-based pages.

    Returns:
        text (str): Extracted plain text
    """

    if not os.path.exists(file_path):
        print(f"⚠️ File not found: {file_path}")
        return ""

    ext = os.path.splitext(file_path)[1].lower()
    text = ""

    try:
        # -----------------------
        # 📄 PDF Resumes
        # -----------------------
        if ext == ".pdf":
            with pdfplumber.open(file_path) as pdf:
                for page_number, page in enumerate(pdf.pages, start=1):
                    try:
                        page_text = page.extract_text()
                        # OCR fallback if the page is scanned or empty
                        if not page_text or len(page_text.strip()) < 30:
                            img = page.to_image(resolution=300).original
                            ocr_text = pytesseract.image_to_string(img)
                            text += (ocr_text or "") + "\n"
                        else:
                            text += page_text + "\n"
                    except Exception as e:
                        print(f"⚠️ Error reading page {page_number} of {file_path}: {e}")

        # -----------------------
        # 📘 DOCX Resumes
        # -----------------------
        elif ext == ".docx":
            try:
                doc = Document(file_path)
                text = "\n".join(p.text for p in doc.paragraphs if p.text.strip())
            except Exception as e:
                print(f"⚠️ Error reading DOCX file {file_path}: {e}")

        # -----------------------
        # 🖼️ Image Resumes (PNG, JPG, JPEG)
        # -----------------------
        elif ext in [".png", ".jpg", ".jpeg"]:
            try:
                img = Image.open(file_path)
                text = pytesseract.image_to_string(img)
            except Exception as e:
                print(f"⚠️ Error reading image file {file_path}: {e}")

        else:
            print(f"⚠️ Unsupported file format: {ext}")
            return ""

    except Exception as e:
        print(f"❌ Error processing {file_path}: {e}")

    # -----------------------
    # 🧹 Clean extracted text
    # -----------------------
    text = (
        text.encode("utf-8", errors="ignore")
        .decode("utf-8", errors="ignore")
        .replace("\n", " ")
        .replace("\r", " ")
        .replace("\t", " ")
        .replace("  ", " ")
        .strip()
    )

    if not text:
        print(f"⚠️ No text extracted from {file_path}")
    else:
        print(f"✅ Successfully extracted text from {file_path} ({len(text)} chars)")

    return text
