# Sistema de Reconocimiento de Placas

## Descripción General
El programa utiliza una cámara externa para detectar la placa y enviarla al servidor. En el servidor, una IA externa (RT-DETR) lee la placa y envía la imagen y coordenadas a `OCR.py` y `main.py`, que convierten la imagen a texto y lo buscan en la Base de Datos con ayuda de `db.py`. Finalmente, envía una respuesta indicando si la placa ya está en la Base de Datos o no.

## Prerrequisitos
- Python 3.8 o superior
- Tesseract OCR instalado (para el reconocimiento de texto)
- Una cámara externa compatible con RTSP (opcional, para modo video)

## Instalación

### Crear y activar el entorno virtual
1. Crear el entorno virtual:
   ```
   python -m venv venv
   ```

2. Activar el entorno virtual:
   ```
   venv\Scripts\activate
   ```

### Instalar dependencias
Instala las dependencias necesarias ejecutando:
```
pip install opencv-python pytesseract pillow numpy
```

## Uso

### Ejecutar el programa principal
Para ejecutar el sistema de reconocimiento de placas:
```
python main.py
```

Por defecto, se ejecuta en modo de prueba (procesando imágenes de `test/data`).

### Ejecutar OCR en detecciones
Para procesar un archivo JSON de detecciones:
```
python OCR.py [archivo_json] [--no-save]
```
- `archivo_json`: Ruta al archivo JSON de detecciones (por defecto: `detecciones.json`)
- `--no-save`: No guardar la placa detectada de vuelta en el JSON

## Configuración
El programa utiliza variables de entorno para configuración:

- `MODE`: Modo de ejecución (`test` para procesar imágenes, `video` para stream RTSP). Por defecto: `test`
- `RTSP_URL`: URL del stream RTSP para el modo video. Por defecto: `rtsp://user:pass@192.168.1.100:554/Streaming/Channels/102`
- `SHOW`: Mostrar ventana con la imagen procesada (`1` para sí, `0` para no). Por defecto: `0`
- `AUTO_REGISTER`: Registrar automáticamente placas desconocidas en la DB (`1` para sí, `0` para no). Por defecto: `0`

Ejemplo de ejecución con variables de entorno:
```
MODE=video RTSP_URL=rtsp://tu_url_aqui SHOW=1 python main.py
```

## Pruebas
Para ejecutar las pruebas, asegúrate de tener imágenes en `test/data` y ejecuta:
```
python main.py
```
Con `MODE=test` (por defecto), procesará las imágenes en el directorio de pruebas.

## Arquitectura
El sistema está compuesto por varios componentes que interactúan para detectar y reconocer placas de vehículos:

- **Cámara**: Dispositivo externo para capturar imágenes de placas.
- **Servidor**: Recibe y procesa las imágenes capturadas.
- **RT-DETR**: Modelo de IA externa para localizar placas en las imágenes.
- **OCR.py**: Módulo para convertir imágenes de placas a texto.
- **main.py**: Orquestador principal del flujo de trabajo.
- **db.py**: Maneja operaciones de base de datos y búsqueda de placas.
- **utils.py**: Utilidades auxiliares, como validación de placas.

## Flujo de Trabajo
1. La cámara captura una imagen de la placa.
2. La imagen se envía al servidor.
3. RT-DETR detecta la ubicación de la placa y extrae coordenadas.
4. La imagen y coordenadas se pasan a OCR.py y main.py.
5. OCR convierte la imagen a texto.
6. db.py busca el texto en la base de datos.
7. Se envía una respuesta (placa encontrada o no encontrada).

## Licencia
Este proyecto está bajo la Licencia MIT. Ver el archivo `LICENSE` para más detalles.