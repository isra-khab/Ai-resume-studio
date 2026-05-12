# This file reads the resume (PDF or Word) and extracts the text from it

import pdfplumber          # Library to read PDF files
import docx                # Library to read Word files

def read_resume(file):
    """
    This function takes an uploaded file,
    checks if it's PDF or Word,
    and returns the text inside it.
    """

    # Get the file name to check its type
    file_name = file.name

    # ---- If the file is a PDF ----
    if file_name.endswith(".pdf"):
        text = ""  # Start with empty text
        with pdfplumber.open(file) as pdf:
            for page in pdf.pages:           # Go through every page
                text += page.extract_text()  # Extract text from each page
        return text

    # ---- If the file is a Word document ----
    elif file_name.endswith(".docx"):
        doc = docx.Document(file)   # Open the Word file
        text = ""
        for paragraph in doc.paragraphs:   # Go through every paragraph
            text += paragraph.text + "\n"  # Add each paragraph to text
        return text

    # ---- If file type is not supported ----
    else:
        return None  # Return nothing if file type is wrong