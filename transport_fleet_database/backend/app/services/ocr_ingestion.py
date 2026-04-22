from pathlib import Path

import cv2
import pytesseract


def extract_text_from_image(image_path: Path) -> str:
    image = cv2.imread(str(image_path))
    if image is None:
        raise ValueError(f'Could not read image: {image_path}')

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    denoised = cv2.fastNlMeansDenoising(gray)
    _, thresh = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return pytesseract.image_to_string(thresh)


def parse_ocr_text(text: str) -> dict:
    """Simple keyword mapper; replace with robust parser for production."""
    result = {}
    for line in text.splitlines():
        lower = line.lower()
        if 'cash' in lower:
            result['cash_line'] = line
        if 'card' in lower:
            result['card_line'] = line
        if 'petrol' in lower:
            result['petrol_line'] = line
    return result
