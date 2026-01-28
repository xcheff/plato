import os
from typing import List, Tuple
import numpy as np
import cv2
import torch


try:
    import requests
except Exception:
    requests = None


# Limit threads to reduce memory/CPU contention on small devices
os.environ.setdefault('OMP_NUM_THREADS', '1')
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
torch.set_num_threads(1)


class PlateDetector:
    """Local PyTorch detector.

    Expects the model to return detections as Nx>=5 arrays: [x1,y1,x2,y2,conf,...]
    Coordinates are expected in pixels (if normalized, adjust postprocessing).
    """

    def __init__(self, model_path: str, input_size: Tuple[int, int] = (320, 240), device: str = 'cpu', conf_thresh: float = 0.4):
        self.device = torch.device(device)
        self.input_size = input_size  # (width, height)
        self.conf_thresh = float(conf_thresh)

        # load model once
        self.model = torch.load(model_path, map_location=self.device)
        if hasattr(self.model, 'eval'):
            self.model.eval()
        try:
            self.model.to(self.device)
        except Exception:
            pass

    def _preprocess(self, frame: np.ndarray) -> Tuple[np.ndarray, float, float]:
        h, w = frame.shape[:2]
        tw, th = self.input_size
        resized = cv2.resize(frame, (tw, th))
        img = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB).astype('float32') / 255.0
        img = np.transpose(img, (2, 0, 1))[None]
        scale_x = w / float(tw)
        scale_y = h / float(th)
        return img, scale_x, scale_y

    def detect(self, frame: np.ndarray) -> List[Tuple[int, int, int, int]]:
        try:
            img, scale_x, scale_y = self._preprocess(frame)
            inp = torch.from_numpy(img).to(self.device)
            with torch.no_grad():
                out = self.model(inp)

            if isinstance(out, (list, tuple)):
                out0 = out[0]
            else:
                out0 = out

            if isinstance(out0, torch.Tensor):
                dets = out0.cpu().numpy()
            else:
                dets = np.array(out0)

            boxes = []
            for det in dets:
                if len(det) < 5:
                    continue
                x1, y1, x2, y2, conf = det[:5]
                if conf <= self.conf_thresh:
                    continue
                x1 = max(0, int(x1 * scale_x))
                x2 = max(0, int(x2 * scale_x))
                y1 = max(0, int(y1 * scale_y))
                y2 = max(0, int(y2 * scale_y))
                x1 = min(frame.shape[1], x1)
                x2 = min(frame.shape[1], x2)
                y1 = min(frame.shape[0], y1)
                y2 = min(frame.shape[0], y2)
                boxes.append((x1, y1, x2, y2))
            return boxes
        except Exception:
            return []


class PlateDetectorRemote:
    """Remote detector: POSTs JPEG to an HTTP endpoint and parses JSON response.

    The endpoint should return JSON like: {"detections":[{"x1":..,"y1":..,"x2":..,"y2":..,"conf":..}, ...]}
    """

    def __init__(self, model_url: str, conf_thresh: float = 0.4, timeout: float = 1.5, jpeg_q: int = 80):
        if requests is None:
            raise RuntimeError('requests library is required for remote detector')
        self.url = model_url
        self.conf_thresh = float(conf_thresh)
        self.timeout = float(timeout)
        self.jpeg_q = int(jpeg_q)

    def detect(self, frame: np.ndarray) -> List[Tuple[int, int, int, int]]:
        try:
            _, jpg = cv2.imencode('.jpg', frame, [int(cv2.IMWRITE_JPEG_QUALITY), self.jpeg_q])
            files = {'image': ('frame.jpg', jpg.tobytes(), 'image/jpeg')}
            r = requests.post(self.url, files=files, timeout=self.timeout)
            r.raise_for_status()
            data = r.json()
            dets = data.get('detections', data)
            boxes = []
            for d in dets:
                conf = float(d.get('conf', d.get('confidence', 0)))
                if conf < self.conf_thresh:
                    continue
                x1 = int(d.get('x1', 0))
                y1 = int(d.get('y1', 0))
                x2 = int(d.get('x2', 0))
                y2 = int(d.get('y2', 0))
                boxes.append((x1, y1, x2, y2))
            return boxes
        except Exception:
            return []


