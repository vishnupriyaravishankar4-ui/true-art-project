from PIL import Image
import pytesseract

image = Image.open("bmr.jpeg")

text = pytesseract.image_to_string(image)

print(text)