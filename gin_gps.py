from flask import Flask, render_template_string, redirect, url_for
from datetime import datetime

app = Flask(__name__)

class GincanaArquitectura:
    def __init__(self):
        self.equipos = {}
        self.flujo_juego = {
            1: {
                "ubicacion": "Punto de Partida",
                "reto": "Descifra las coordenadas numéricas ocultas en el panel informativo del pasillo principal. Ellas te guiarán a tu próximo destino.",
                "ayuda": "Las coordenadas apuntan al edificio donde se guardan los libros (Biblioteca)."
            },
            2: {
                "ubicacion": "Biblioteca",
                "reto": "Encuentra el símbolo oculto en la portada del libro 'Historia de la Ciudad'. Este te dirá a qué taller acudir.",
                "ayuda": "Busca el símbolo de un compás y una escuadra. Es el lugar donde se construyen maquetas."
            },
            3: {
                "ubicacion": "Talleres",
                "reto": "Completa la figura geométrica proyectada en el patio interno para revelar el mensaje secreto.",
                "ayuda": "La estructura principal a las 12:00 forma un triángulo rectángulo con su sombra."
            },
            4: {
                "ubicacion": "Patios Internos",
                "reto": "¡Has localizado el plano arquitectónico perdido! Dirígete de inmediato a la salida en el corredor principal.",
                "ayuda": "La salida final está justo frente a la secretaría de la facultad."
            }
        }
        self.total_estaciones = len(self.flujo_juego)

    def registrar_equipo(self, equipo_id):
        if equipo_id not in self.equipos:
            self.equipos[equipo_id] = {
                'pista_actual': 1, 
                'tiempo_inicio': datetime.now(),
                'tiempo_fin': None,
                'ayudas_solicitadas': 0,
                'completado': False,
                'ultimo_mensaje': "¡Bienvenido al Challenge! Resuelve el primer acertijo.",
                'error': None
            }
        return self.equipos[equipo_id]

    def escanear_qr(self, equipo_id, qr_escaneado_id):
        if equipo_id not in self.equipos:
            return None
        
        estado = self.equipos[equipo_id]
        estado['error'] = None 
        
        if estado['completado']:
            return estado

        objetivo_actual = estado['pista_actual'] + 1 

        if qr_escaneado_id == objetivo_actual:
            estado['pista_actual'] = objetivo_actual
            estado['ultimo_mensaje'] = f"¡Excelente! Llegaste con éxito a: {self.flujo_juego[objetivo_actual]['ubicacion']}"
            
            if estado['pista_actual'] == self.total_estaciones:
                estado['completado'] = True
                estado['tiempo_fin'] = datetime.now()
        elif qr_escaneado_id <= estado['pista_actual']:
            estado['error'] = "Ya superaste esta estación. Revisa tu objetivo actual."
        else:
            estado['error'] = "Ubicación incorrecta. Este lugar no corresponde a tu pista actual."
            
        return estado

    def solicitar_ayuda(self, equipo_id):
        estado = self.equipos.get(equipo_id)
        if estado and not estado['completado']:
            estado['ayudas_solicitadas'] += 1
            estado['ultimo_mensaje'] = f"Ayuda recibida: {self.flujo_juego[estado['pista_actual']]['ayuda']}"
        return estado

juego = GincanaArquitectura()

# Plantilla HTML con diseño moderno (Estilo minimalista/arquitectónico)
PLANTILLA_UI = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Gincana FICA - Arquitectura</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script>
        // Coordenadas aproximadas de la Universidad Central del Ecuador (Quito)
        const UCE_LAT = -0.2003; 
        const UCE_LON = -78.5042;
        const RADIO_PERMITIDO = 300; // Margen de 300 metros

        // Implementación de la Fórmula de Haversine
        function calcularDistancia(lat1, lon1, lat2, lon2) {
            const R = 6371e3; // Radio de la Tierra en metros
            const phi1 = lat1 * Math.PI/180;
            const phi2 = lat2 * Math.PI/180;
            const deltaPhi = (lat2-lat1) * Math.PI/180;
            const deltaLambda = (lon2-lon1) * Math.PI/180;

            const a = Math.sin(deltaPhi/2) * Math.sin(deltaPhi/2) +
                      Math.cos(phi1) * Math.cos(phi2) *
                      Math.sin(deltaLambda/2) * Math.sin(deltaLambda/2);
            const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a));

            return R * c; 
        }

        function verificarUbicacion() {
            const btn = document.getElementById('btn-ubicacion');
            const mensaje = document.getElementById('mensaje-gps');
            
            btn.innerText = "Buscando satélites...";
            btn.disabled = true;

            if (!navigator.geolocation) {
                mensaje.innerText = "Tu navegador no soporta geolocalización.";
                return;
            }

            navigator.geolocation.getCurrentPosition(
                (position) => {
                    const lat = position.coords.latitude;
                    const lon = position.coords.longitude;
                    const distancia = calcularDistancia(lat, lon, UCE_LAT, UCE_LON);

                    if (distancia <= RADIO_PERMITIDO) {
                        // Desbloquear el juego
                        document.getElementById('pantalla-bloqueo').classList.add('hidden');
                        document.getElementById('contenido-juego').classList.remove('hidden');
                    } else {
                        mensaje.innerHTML = `Estás a <b>${Math.round(distancia)} metros</b> del objetivo. <br>¡Debes estar físicamente en la Facultad para escanear pistas!`;
                        btn.innerText = "Reintentar Verificación";
                        btn.disabled = false;
                    }
                },
                (error) => {
                    mensaje.innerText = "Error GPS: Asegúrate de dar permisos de ubicación y usar un enlace HTTPS.";
                    btn.innerText = "Reintentar Verificación";
                    btn.disabled = false;
                },
                { enableHighAccuracy: true, timeout: 10000, maximumAge: 0 }
            );
        }
    </script>
</head>
<body class="bg-gray-50 text-gray-900 font-sans min-h-screen flex flex-col justify-between">

    <header class="bg-slate-900 text-white text-center py-6 shadow-md border-b-4 border-amber-500">
        <h1 class="text-2xl font-bold tracking-wider uppercase">Gincana Arquitectónica</h1>
        <p class="text-xs text-gray-400 mt-1">Búsqueda del Plano Perdido · UCE</p>
    </header>

    <main class="max-w-md mx-auto w-full p-4 flex-grow flex flex-col justify-center">
        
        <div id="pantalla-bloqueo" class="bg-white rounded-xl shadow-xl p-8 border border-gray-200 text-center">
            <div class="text-5xl mb-4">📍</div>
            <h2 class="text-xl font-bold mb-2">Verificación de Zona</h2>
            <p class="text-sm text-gray-600 mb-6">Para interactuar con esta pista, debemos confirmar que te encuentras dentro del perímetro de la facultad.</p>
            
            <button id="btn-ubicacion" onclick="verificarUbicacion()" class="bg-amber-500 hover:bg-amber-600 text-white font-bold py-3 px-6 rounded-lg w-full transition-colors shadow-md">
                Verificar mi ubicación
            </button>
            <p id="mensaje-gps" class="text-red-500 text-sm mt-4 font-medium h-10"></p>
        </div>

        <div id="contenido-juego" class="hidden bg-white rounded-xl shadow-xl p-6 border border-gray-200">
            
            <div class="flex justify-between items-center mb-6">
                <span class="text-sm font-semibold uppercase tracking-wider text-gray-500">Progreso</span>
                <span class="bg-amber-100 text-amber-800 text-xs font-bold px-3 py-1 rounded-full">
                    Estación {{ estado.pista_actual }} de {{ total }}
                </span>
            </div>

            {% if estado.completado %}
                <div class="text-center py-4">
                    <div class="text-5xl mb-4">🏆</div>
                    <h2 class="text-2xl font-extrabold text-green-600 mb-2">¡Reto Completado!</h2>
                    <p class="text-gray-600 text-sm mb-6">Han recuperado el plano arquitectónico perdido y desbloqueado la salida.</p>
                    <div class="bg-gray-100 p-4 rounded-lg text-left text-sm space-y-2">
                        <p class="font-medium text-gray-700">Resumen de la partida:</p>
                        <p>• Pistas adicionales usadas: <span class="font-bold text-amber-600">{{ estado.ayudas_solicitadas }}</span></p>
                    </div>
                </div>
            {% else %}
                {% if estado.error %}
                    <div class="bg-red-50 border-l-4 border-red-500 p-3 mb-4 rounded shadow-sm">
                        <p class="text-sm text-red-700 font-medium">{{ estado.error }}</p>
                    </div>
                {% endif %}

                <div class="bg-amber-50 border-l-4 border-amber-500 p-3 mb-6 rounded">
                    <p class="text-xs text-amber-800 font-semibold uppercase tracking-wide">Último evento:</p>
                    <p class="text-sm text-amber-900">{{ estado.ultimo_mensaje }}</p>
                </div>

                <div class="mb-6">
                    <h3 class="text-xs font-bold text-gray-400 uppercase tracking-wider mb-2">Misión Actual:</h3>
                    <p class="text-lg text-slate-800 font-medium leading-relaxed">
                        {{ juego_info[estado.pista_actual]['reto'] }}
                    </p>
                </div>

                <div class="mt-8 pt-4 border-t border-gray-100 flex justify-center">
                    <a href="/pedir_ayuda/{{ equipo_id }}" class="text-xs font-bold text-gray-500 hover:text-amber-600 tracking-wide uppercase transition-colors bg-gray-100 hover:bg-amber-50 px-4 py-2 rounded-lg">
                       🏳️ Solicitar Pista Adicional (Penalización)
                    </a>
                </div>
            {% endif %}

        </div>
    </main>

    <footer class="text-center py-4 text-xs text-gray-400 bg-gray-900">
        Facultad de Arquitectura y Urbanismo · UCE 2026
    </footer>

</body>
</html>
"""
@app.route('/iniciar/<equipo_id>')
def iniciar(equipo_id):
    estado = juego.registrar_equipo(equipo_id)
    return render_template_string(PLANTILLA_UI, estado=estado, juego_info=juego.flujo_juego, total=juego.total_estaciones, equipo_id=equipo_id)

@app.route('/escanear/<equipo_id>/<int:qr_id>')
def escanear(equipo_id, qr_id):
    estado = juego.escanear_qr(equipo_id, qr_id)
    if not estado:
        return "Equipo no encontrado", 404
    return render_template_string(PLANTILLA_UI, estado=estado, juego_info=juego.flujo_juego, total=juego.total_estaciones, equipo_id=equipo_id)

@app.route('/pedir_ayuda/<equipo_id>')
def ayuda(equipo_id):
    estado = juego.solicitar_ayuda(equipo_id)
    if not estado:
        return "Equipo no encontrado", 404
    return render_template_string(PLANTILLA_UI, estado=estado, juego_info=juego.flujo_juego, total=juego.total_estaciones, equipo_id=equipo_id)

if __name__ == '__main__':
    # host='0.0.0.0' permite que el servidor escuche peticiones externas (clave para AWS)
    app.run(host='0.0.0.0', port=5000, debug=True)