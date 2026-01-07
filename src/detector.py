import os
import time
import numpy as np
import cv2
import torch

os.environ.setdefault('OMP_NUM_THREADS', '1')
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
torch.set_num_threads(1)


class PlateDetector:
    def __init__(self, model_path, input_size=(320, 240), device='cpu', conf_thresh=0.4):
        self.device = torch.device(device)
        self.input_size = input_size  # (width, height)
        self.conf_thresh = conf_thresh
        # load model once on CPU
        try:
            self.model = torch.load(model_path, map_location=self.device)
        except Exception:
            self.model = torch.load(model_path)

        if hasattr(self.model, 'eval'):
            self.model.eval()
        try:
            self.model.to(self.device)
        except Exception:
            pass

    def _preprocess(self, frame):
        h, w = frame.shape[:2]
        tw, th = self.input_size
        resized = cv2.resize(frame, (tw, th))
        img = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
        img = img.astype('float32') / 255.0
        img = np.transpose(img, (2, 0, 1))
        img = np.expand_dims(img, 0)
        scale_x = w / float(tw)
        scale_y = h / float(th)
        return img, scale_x, scale_y

    def detect(self, frame):
        try:
            img, scale_x, scale_y = self._preprocess(frame)
            inp = torch.from_numpy(img).to(self.device)
            with torch.no_grad():
                out = self.model(inp)

            # normalize output to numpy array of detections [x1,y1,x2,y2,conf,...]
            if isinstance(out, (list, tuple)):
                out0 = out[0]
            else:
                out0 = out

            if isinstance(out0, torch.Tensor):
                dets = out0.cpu().numpy()
            else:
                dets = np.array(out0)

            plates = []
            for det in dets:
                if len(det) < 5:
                    continue
                x1, y1, x2, y2, conf = det[:5]
                if conf <= self.conf_thresh:
                    continue
                # scale coords back to original frame
                x1 = int(x1 * scale_x)
                x2 = int(x2 * scale_x)
                y1 = int(y1 * scale_y)
                y2 = int(y2 * scale_y)
                x1 = max(0, x1)
                y1 = max(0, y1)
                x2 = min(frame.shape[1], x2)
                y2 = min(frame.shape[0], y2)
                plates.append((x1, y1, x2, y2))

            return plates
        except Exception:
            return []