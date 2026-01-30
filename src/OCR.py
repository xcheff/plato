import pytesseract
from typing import Optional
from PIL import Image



def get_plate(image_path: str) -> Optional[str]:
    with Image.open(image_path) as image:
        text = pytesseract.image_to_string(image)
    plate = text.strip()
    return plate or None


def read_plate(image) -> Optional[str]:
    """Reads plate text from an image (numpy array or file path).
    Compatible with main.py usage.
    """
    try:
        if isinstance(image, str):
            # If it's a file path
            return get_plate(image)
        else:
            # If it's a numpy array (from detector crop)
            pil_image = Image.fromarray(image)
            text = pytesseract.image_to_string(pil_image)
            plate = text.strip()
            return plate or None
    except Exception as e:
        print(f"Error reading plate: {e}")
        return None

if __name__ == "__main__":
    image_path = r"C:\Users\zeixi\Codigos\plate_recognition\test\data\placa1.jpg"
    plate = get_plate(image_path)
    if plate:
        print(f"Detected plate: {plate}")
    else:
        print("No plate detected.")