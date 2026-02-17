import json
import cv2
import numpy as np
from typing import Dict
from pathlib import Path


class RTDETRSimulator:
    """Simulates RT-DETR detections."""
    
    def detect(self, image_path: str) -> Dict:
        """Simulate RT-DETR detection."""
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Cannot read image: {image_path}")
        
        h, w = image.shape[:2]
        
        # Mock detection: license plate in bottom-center area
        x_min, y_min, x_max, y_max = 0.15, 0.65, 0.85, 0.95
        x_min_px = int(x_min * w)
        y_min_px = int(y_min * h)
        x_max_px = int(x_max * w)
        y_max_px = int(y_max * h)
        
        detection = {
            "class_id": 0,
            "class_name": "license_plate",
            "confidence": 0.92,
            "bbox": {
                "x_min": x_min_px,
                "y_min": y_min_px,
                "x_max": x_max_px,
                "y_max": y_max_px,
                "width": x_max_px - x_min_px,
                "height": y_max_px - y_min_px
            }
        }
        
        return {
            "image_path": image_path,
            "image": image,
            "detections": [detection]
        }


if __name__ == "__main__":
    simulator = RTDETRSimulator()
    test_image = r"C:\Users\zeixi\Codigos\plate_recognition\test\data\placa2 - copia.jpg"
    
    try:
        results = simulator.detect(test_image)
        json_data = {
            "image_path": results["image_path"],
            "detections": results["detections"]
        }
        
        json_file = Path(__file__).parent.parent / "detecciones.json"
        with open(json_file, "w") as f:
            json.dump(json_data, f, indent=2)
        
        print(f"JSON saved")
    except Exception as e:
        print(f"Error: {e}")
