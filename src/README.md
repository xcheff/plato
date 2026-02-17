# Plate Recognition System

## Overview
The program uses an external camera to detect the plate and send it to the server. On the server, an external AI (RT-DETR) reads the plate and sends the image and coordinates to `OCR.py` and `main.py`, which convert the image to text and search it in the Database with help of `db.py`. Finally, it sends a response indicating whether the plate is already in the Database or not.

## Architecture

## Key Components

- **Camera**: External camera for plate detection
- **Server**: Receives and processes the captured images
- **RT-DETR**: External AI model for plate localization
- **OCR.py**: Converts plate image to text
- **main.py**: Orchestrates the workflow
- **db.py**: Database operations and plate lookup

## Workflow

1. Camera captures plate image
2. Image is sent to server
3. RT-DETR detects plate location and extracts coordinates
4. Image and coordinates are passed to OCR.py and main.py
5. OCR converts image to text
6. db.py searches the text in the database
7. Response is sent (plate found or not found)