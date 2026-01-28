import os
os.environ.setdefault('OMP_NUM_THREADS', '1')
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
os.environ.setdefault('MKL_NUM_THREADS', '1')

import time
import cv2
from detector import PlateDetector, PlateDetectorRemote
from OCR import read_plate
from utils import placa_valida, votar
from db import buscar_placa

# RTSP source (replace with your stream)
RTSP = os.getenv('RTSP_URL', 'rtsp://user:pass@192.168.1.100:554/Streaming/Channels/102')
# If SHOW=1 then display frames (useful for debugging). Default: headless.
SHOW = os.getenv('SHOW', '0') == '1'
# Maximum time between processing frames (seconds). Keep <= 1.9 to meet <2s
PROCESS_INTERVAL = float(os.getenv('PROCESS_INTERVAL', '1.5'))

cap = cv2.VideoCapture(RTSP, cv2.CAP_FFMPEG)
model_type = os.getenv('MODEL_TYPE', 'local')
if model_type == 'remote':
    model_url = os.getenv('MODEL_URL')
    if not model_url:
        raise RuntimeError('MODEL_TYPE=remote but MODEL_URL is not set')
    detector = PlateDetectorRemote(model_url)
else:
    detector = PlateDetector('models/rtdetr_placas_co.pth', input_size=(320, 240))

last_process = 0.0

try:
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        now = time.time()
        if now - last_process >= PROCESS_INTERVAL:
            last_process = now
            t0 = time.time()
            plates = detector.detect(frame)

            for (x1, y1, x2, y2) in plates:
                crop = frame[y1:y2, x1:x2]
                placa = read_plate(crop)

                if placa and placa_valida(placa):
                    placa_final = votar(placa)

                    if placa_final:
                        data = buscar_placa(placa_final)
                        if data:
                            print("✔ AUTORIZADO:", placa_final)
                        else:
                            print("❌ NO REGISTRADO:", placa_final)

                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

            t1 = time.time()
            print(f"Processed in {t1 - t0:.2f}s, {len(plates)} plates")

        if SHOW:
            cv2.imshow('LPR', frame)
            if cv2.waitKey(1) & 0xFF == 27:
                break

finally:
    cap.release()
    if SHOW:
        cv2.destroyAllWindows()