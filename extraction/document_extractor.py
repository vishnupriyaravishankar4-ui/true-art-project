import os

from extraction.pdf_extractor import extract_bmr_data
from ocr.ocr_extractor import extract_bmr_ocr_fields

from PIL import Image
import pytesseract
from ocr.artwork_ocr_extractor import extract_artwork_ocr_fields

def extract_document_data(filepath):

    extension = os.path.splitext(filepath)[1].lower()

    # PDF files
    if extension == ".pdf":
        return extract_bmr_data(filepath)

    # Image files
    elif extension in [".jpg", ".jpeg", ".png"]:

        image = Image.open(filepath)

        text = pytesseract.image_to_string(image)

        print("\n================ OCR OUTPUT ================\n")
        print(text)
        print("\n===========================================\n")

        return extract_bmr_ocr_fields(text)

    else:
        raise ValueError(
            f"Unsupported file type: {extension}"
        )