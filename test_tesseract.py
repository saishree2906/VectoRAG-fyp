import os

os.environ["TESSDATA_PREFIX"] = r"C:\Users\New\AppData\Local\Programs\Tesseract-OCR\tessdata"
os.environ["PATH"] += r";C:\Users\New\AppData\Local\Programs\Tesseract-OCR"

import pytesseract

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Users\New\AppData\Local\Programs\Tesseract-OCR\tesseract.exe"
)

print("Tesseract path:", pytesseract.pytesseract.tesseract_cmd)
print("Tesseract version:", pytesseract.get_tesseract_version())
