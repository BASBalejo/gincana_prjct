import qrcode
import os

# --- CONFIGURACIÓN ---
# Tu enlace seguro de ngrok que obtuviste en AWS
IP_SERVIDOR = "https://overcook-agency-wriggle.ngrok-free.dev" 

# Carpeta donde se guardarán las imágenes en tu computadora
CARPETA_SALIDA = "QRs_Gincana"
os.makedirs(CARPETA_SALIDA, exist_ok=True)

# --- CONFIGURACIÓN DE ESTACIONES ---
# Tenemos 4 estaciones en total según la lógica de nuestra aplicación
estaciones = {
    1: "Punto_Partida",
    2: "Biblioteca",
    3: "Talleres",
    4: "Patios_Internos"
}

# --- GENERACIÓN DE CÓDIGOS ---
for numero_pista, lugar in estaciones.items():
    # Construimos la URL exacta y genérica que irá dentro del QR
    url = f"{IP_SERVIDOR}/escanear/{numero_pista}"
    
    # Configuramos el diseño del QR
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H, # Alta corrección (útil si se dobla o ensucia el papel)
        box_size=10,
        border=4,
    )
    qr.add_data(url)
    qr.make(fit=True)

    # Creamos la imagen en blanco y negro
    imagen = qr.make_image(fill_color="black", back_color="white")
    
    # Guardamos el archivo con un nombre claro para que no te confundas al imprimirlos
    nombre_archivo = f"{CARPETA_SALIDA}/QR_Pista_{numero_pista}_{lugar}.png"
    imagen.save(nombre_archivo)
    
    print(f"✅ Generado: {nombre_archivo} -> Apunta a: {url}")

print("\n¡Todos los códigos QR han sido generados con éxito!")