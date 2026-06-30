from flask import Flask, render_template, request, jsonify, session
import math

app = Flask(__name__)
app.secret_key = 'clave_secreta_para_gincana_aws' # Cambia esto en producción

# Coordenadas objetivo (Ejemplo: Facultad de Arquitectura UCE / Quito)
TARGET_LAT = -0.199560
TARGET_LON = -78.504530

def haversine(lat1, lon1, lat2, lon2):
    # Cálculo de distancia entre dos coordenadas en metros
    R = 6371000 
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)
    a = math.sin(delta_phi / 2.0)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2.0)**2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

@app.route('/')
def index():
    # Inicializar estado de las piezas si no existen
    for i in range(1, 5):
        if f'pieza_{i}' not in session:
            session[f'pieza_{i}'] = False
    return render_template('index.html', session=session)

@app.route('/reto/biblioteca', methods=['POST'])
def reto_biblioteca():
    data = request.get_json()
    respuesta = data.get('respuesta', '').lower().strip()
    if respuesta == 'firmeza utilidad y belleza':
        session['pieza_1'] = True
        return jsonify({"status": "success", "message": "¡Pieza 1 desbloqueada!"})
    return jsonify({"status": "error", "message": "Mensaje incorrecto."})

@app.route('/reto/corredores', methods=['POST'])
def reto_corredores():
    data = request.get_json()
    simbolos = data.get('simbolos', [])
    # Validar que enviaron los 3 símbolos correctos
    esperados = ['proporcion aurea', 'compas', 'modulor']
    if all(s.lower().strip() in esperados for s in simbolos) and len(simbolos) == 3:
        session['pieza_2'] = True
        return jsonify({"status": "success", "message": "¡Pieza 2 desbloqueada!"})
    return jsonify({"status": "error", "message": "Símbolos incompletos o incorrectos."})

@app.route('/reto/patios', methods=['POST'])
def reto_patios():
    data = request.get_json()
    lat = float(data.get('lat', 0))
    lon = float(data.get('lon', 0))
    distancia = haversine(lat, lon, TARGET_LAT, TARGET_LON)
    
    if distancia <= 10.0: # Margen de error de 10 metros
        session['pieza_3'] = True
        return jsonify({"status": "success", "message": "¡Pieza 3 desbloqueada!"})
    return jsonify({"status": "error", "message": f"Estás a {int(distancia)} metros del objetivo."})

@app.route('/reto/talleres', methods=['POST'])
def reto_talleres():
    # En una implementación completa, aquí se valida el ensamble 3D. 
    # Por ahora simulamos que el frontend envía el éxito.
    session['pieza_4'] = True
    return jsonify({"status": "success", "message": "¡Pieza 4 desbloqueada!"})

@app.route('/reset')
def reset():
    session.clear()
    return "Sesión reiniciada. <a href='/'>Volver</a>"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=80, debug=True)