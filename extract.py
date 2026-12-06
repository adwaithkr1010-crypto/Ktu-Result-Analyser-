import pdfplumber

with pdfplumber.open("result.pdf") as pdf:
    text = ""
    for page in pdf.pages:
        text += page.extract_text() + "\n"

print(text[:1000])