import os
os.environ.setdefault('OMP_NUM_THREADS', '1')
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
os.environ.setdefault('MKL_NUM_THREADS', '1')

import sys
import time
import cv2
from pathlib import Path
from OCR import read_plate
from utils import placa_valida, votar
import db

# Configuration
MODE = os.getenv('MODE', 'test')  # 'test' or 'video'
RTSP = os.getenv('RTSP_URL', 'rtsp://user:pass@192.168.1.100:554/Streaming/Channels/102')
SHOW = os.getenv('SHOW', '0') == '1'
# If AUTO_REGISTER=1, unknown plates will be automatically inserted into the DB with placeholder data
AUTO_REGISTER = os.getenv('AUTO_REGISTER', '0') == '1'


def test_mode():
    """Process images from test/data directory."""
    print("📷 Running in TEST mode (processing images)")
    
    test_dir = Path(__file__).parent.parent / 'test' / 'data'
    
    if not test_dir.exists():
        print(f"❌ Test directory not found: {test_dir}")
        return
    
    image_files = list(test_dir.glob('*.jpg')) + list(test_dir.glob('*.png'))
    
    if not image_files:
        print(f"❌ No images found in {test_dir}")
        return
    
    print(f"✔ Found {len(image_files)} images")
    
    for image_path in image_files:
        print(f"\n📄 Processing: {image_path.name}")
        
        # Read plate directly from image
        placa = read_plate(str(image_path))
        
        if placa:
            print(f"  Detected text: {placa}")
            
            if placa_valida(placa):
                placa_final = votar(placa)
                
                if placa_final:
                    data = db.buscar_placa(placa_final)
                    if data:
                        print(f"  ✔ AUTORIZADO: {placa_final}")
                    else:
                        print(f"  ❌ NO REGISTRADO: {placa_final}")

                        # If AUTO_REGISTER is enabled we keep the old automatic behavior
                        if AUTO_REGISTER:
                            ok = db.registrar_placa(placa_final, propietario="AUTO", vehiculo="AUTO")
                            print(f"  ➕ Registrada automáticamente: {placa_final}" if ok else "  ❌ Falló registro automático")
                        else:
                            # Interactive prompt (only if running in a TTY)
                            try:
                                if sys.stdin.isatty():
                                    yn = input(f"  ¿Registrar placa {placa_final}? [y/N]: ").strip().lower()
                                else:
                                    yn = "n"
                            except Exception:
                                yn = "n"

                            if yn in ("y", "yes"):
                                try:
                                    propietario = input("  Propietario (dejar vacío = 'AUTO'): ").strip() or "AUTO"
                                    vehiculo = input("  Vehículo (dejar vacío = 'AUTO'): ").strip() or "AUTO"
                                except Exception:
                                    propietario, vehiculo = "AUTO", "AUTO"

                                ok = db.registrar_placa(placa_final, propietario=propietario, vehiculo=vehiculo)
                                print(f"  ➕ Registrada: {placa_final}" if ok else "  ❌ Falló registro")
                            else:
                                print(f"  ➖ No registrada")
                else:
                    print(f"  ⚠️  Voting failed for: {placa}")
                    # Forward raw OCR result to the database for inspection/lookup
                    data_raw = db.buscar_placa(placa)
                    if data_raw:
                        print(f"  ✔ AUTORIZADO (raw): {placa}")
                    else:
                        print(f"  ❌ NO REGISTRADO (raw): {placa}")
                        # In test mode respect AUTO_REGISTER like we do for finalized plates
                        if AUTO_REGISTER:
                            ok = db.registrar_placa(placa, propietario="AUTO", vehiculo="AUTO")
                            print(f"  ➕ Registrada automáticamente: {placa}" if ok else "  ❌ Falló registro automático")
            else:
                print(f"  ⚠️  Invalid plate format: {placa}")
        else:
            print(f"  ❌ No text detected")
        
        # Show image if requested
        if SHOW:
            img = cv2.imread(str(image_path))
            cv2.imshow('OCR Test', img)
            cv2.waitKey(2000)  # Show for 2 seconds
    
    if SHOW:
        cv2.destroyAllWindows()


def video_mode():
    """Process video stream without plate detection (full frame)."""
    print("🎥 Running in VIDEO mode (full frame processing)")
    
    cap = cv2.VideoCapture(RTSP, cv2.CAP_FFMPEG)
    
    if not cap.isOpened():
        print(f"❌ Cannot open video source: {RTSP}")
        return
    
    print("✔ Video source opened")
    last_process = 0.0
    PROCESS_INTERVAL = float(os.getenv('PROCESS_INTERVAL', '1.5'))
    
    try:
        frame_count = 0
        while True:
            ret, frame = cap.read()
            if not ret:
                print("❌ Failed to read frame")
                break
            
            frame_count += 1
            now = time.time()
            
            if now - last_process >= PROCESS_INTERVAL:
                last_process = now
                t0 = time.time()
                
                # Process full frame (no detector needed)
                placa = read_plate(frame)
                
                if placa:
                    print(f"Frame {frame_count}: Detected: {placa}", end="")
                    
                    if placa_valida(placa):
                        placa_final = votar(placa)
                        
                        if placa_final:
                            data = db.buscar_placa(placa_final)
                            if data:
                                print(f" ✔ AUTORIZADO: {placa_final}")
                            else:
                                print(f" ❌ NO REGISTRADO: {placa_final}")
                                # No registrar automáticamente en modo video (registrado deshabilitado por preferencia del usuario)
                        else:
                            print(" (voting failed)")
                            # Forward raw OCR result to the database for inspection/lookup (no auto-register in video mode)
                            data_raw = db.buscar_placa(placa)
                            if data_raw:
                                print(f" ✔ AUTORIZADO (raw): {placa}")
                            else:
                                print(f" ❌ NO REGISTRADO (raw): {placa}")
                    else:
                        print(" (invalid format)")
                
                t1 = time.time()
                print(f"  Processed in {t1 - t0:.2f}s")
            
            if SHOW:
                cv2.imshow('LPR', frame)
                if cv2.waitKey(1) & 0xFF == 27:  # ESC key
                    break
    
    except KeyboardInterrupt:
        print("\n⏹️  Interrupted by user")
    finally:
        cap.release()
        if SHOW:
            cv2.destroyAllWindows()


if __name__ == "__main__":
    if MODE == 'test':
        test_mode()
    elif MODE == 'video':
        video_mode()
    else:
        print(f"❌ Unknown mode: {MODE}")
        print("Available modes: 'test' or 'video'")
        sys.exit(1)
