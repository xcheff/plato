import pytesseract
from typing import Optional
from PIL import Image


""" def read_plate(img, max_width=300):
    if img is None or getattr(img, 'size', 0) == 0:
        return ""

    h, w = img.shape[:2]
    if w > max_width:
        scale = max_width / float(w)
        img = cv2.resize(img, (int(w * scale), int(h * scale)))

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    gray = cv2.bilateralFilter(gray, 5, 75, 75)
    gray = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]

    config = "--psm 7 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    try:
        text = pytesseract.image_to_string(gray, config=config)
    except Exception:
        text = ""

    return text.strip()

 """

def get_plate(image_path: str) -> Optional[str]:
    with Image.open(image_path) as image:
        text = pytesseract.image_to_string(image)
    plate = text.strip()
    return plate or None

if __name__ == "__main__":
    image_path = r"C:\Users\zeixi\Codigos\plate_recognition\test\data\placa1.jpg"
    plate = get_plate(image_path)
    if plate:
        print(f"Detected plate: {plate}")
    else:
        print("No plate detected.")