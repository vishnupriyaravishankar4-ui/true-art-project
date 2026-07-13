from PIL import Image
import pytesseract

from ocr.ocr_extractor import extract_bmr_ocr_fields

image = Image.open("bmr.jpeg")

text = pytesseract.image_to_string(image)

fields = extract_bmr_ocr_fields(text)

print(fields)