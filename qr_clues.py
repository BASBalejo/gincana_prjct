import qrcode
import os

# --- CONFIGURACIÓN ---
# Si estás en AWS, pon tu IP pública (ej: "http://54.210.xx.xx:5000")
# Si vas a probar ngrok, pon la URL que te da ngrok (ej: "https://tu-url.ngrok-free.app")
IP_SERVIDOR = "http://127.0.0.1:5000" 

# El nombre del equipo para el cual estamos generando la ruta
EQUIPO = "equipo_alfa"

# Carpeta donde se guardarán las imágenes
CARPETA_SALIDA = "QRs_Gincana"
os.makedirs(CARPETA_SALIDA, exist_ok=True)

# --- GENERACIÓN DE CÓDIGOS ---
# Tenemos 4 estaciones en total según nuestro código
estaciones = {
    1: "Punto_Partida",
    2: "Biblioteca",
    3: "Talleres",
    4: "Patios_Internos"
}

for numero_pista, lugar in estaciones.items():
    # Construimos la URL exacta que irá dentro del QR
    url = f"{IP_SERVIDOR}/escanear/{EQUIPO}/{numero_pista}"
    
    # Configuramos el diseño del QR
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H, # Alta corrección (útil si se ensucia el papel)
        box_size=10,
        border=4,
    )
    qr.add_data(url)
    qr.make(fit=True)

    # Creamos la imagen
    imagen = qr.make_image(fill_color="black", back_color="white")
    
    # Guardamos el archivo con un nombre claro para que no te confundas al imprimirlos
    nombre_archivo = f"{CARPETA_SALIDA}/QR_Pista_{numero_pista}_{lugar}.png"
    imagen.save(nombre_archivo)
    
    print(f"✅ Generado: {nombre_archivo} -> Apunta a: {url}")

print("\n¡Todos los códigos QR han sido generados con éxito!")