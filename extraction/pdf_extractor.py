import fitz


def extract_text_from_pdf(pdf_path):

    document = fitz.open(pdf_path)

    text = ""

    for page in document:
        text += page.get_text()

    document.close()

    return text


def extract_fields(text):

    data = {}

    lines = text.split("\n")

    for line in lines:

        if ":" in line:

            key, value = line.split(":", 1)

            data[key.strip()] = value.strip()

    return data

def extract_bmr_data(pdf_path):

    text = extract_text_from_pdf(pdf_path)

    data = extract_fields(text)

    return data