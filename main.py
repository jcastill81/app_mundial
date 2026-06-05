import numpy as np
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from scipy.stats import poisson

app = FastAPI(title="Motor Analítico Contextual - Mundial 2026")

# Configuración de CORS para conectar con el Frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# BASE DE DATOS MAESTRA AVANZADA (48 Selecciones)
# racha: 1.1 (Excelente), 1.0 (Regular), 0.9 (Preocupante)
HISTORICO_EQUIPOS = {
    # --- CONMEBOL ---
    "Argentina": {
        "goles_favor": 34, "goles_contra": 7, "partidos": 15, "corners_favor": 5.8, "tarjetas_recibidas": 1.4, "racha": 1.1, "confederacion": "CONMEBOL",
        "goleadores": [{"nombre": "Lionel Messi", "cuota_goles": 0.35}, {"nombre": "Lautaro Martínez", "cuota_goles": 0.30}]
    },
    "Brasil": {
        "goles_favor": 28, "goles_contra": 13, "partidos": 15, "corners_favor": 6.0, "tarjetas_recibidas": 1.8, "racha": 0.9, "confederacion": "CONMEBOL",
        "goleadores": [{"nombre": "Vinícius Júnior", "cuota_goles": 0.35}, {"nombre": "Rodrygo", "cuota_goles": 0.25}]
    },
    "Uruguay": {
        "goles_favor": 27, "goles_contra": 12, "partidos": 15, "corners_favor": 5.4, "tarjetas_recibidas": 2.1, "racha": 1.1, "confederacion": "CONMEBOL",
        "goleadores": [{"nombre": "Darwin Núñez", "cuota_goles": 0.40}, {"nombre": "Federico Valverde", "cuota_goles": 0.15}]
    },
    "Colombia": {
        "goles_favor": 24, "goles_contra": 10, "partidos": 15, "corners_favor": 5.1, "tarjetas_recibidas": 2.3, "racha": 1.0, "confederacion": "CONMEBOL",
        "goleadores": [{"nombre": "Luis Díaz", "cuota_goles": 0.35}, {"nombre": "James Rodríguez", "cuota_goles": 0.20}]
    },
    "Ecuador": {
        "goles_favor": 16, "goles_contra": 9, "partidos": 15, "corners_favor": 4.6, "tarjetas_recibidas": 2.0, "racha": 1.0, "confederacion": "CONMEBOL",
        "goleadores": [{"nombre": "Enner Valencia", "cuota_goles": 0.45}, {"nombre": "Kendry Páez", "cuota_goles": 0.20}]
    },
    "Paraguay": {
        "goles_favor": 10, "goles_contra": 11, "partidos": 15, "corners_favor": 4.2, "tarjetas_recibidas": 2.5, "racha": 0.9, "confederacion": "CONMEBOL",
        "goleadores": [{"nombre": "Antonio Sanabria", "cuota_goles": 0.35}, {"nombre": "Miguel Almirón", "cuota_goles": 0.25}]
    },
    "Venezuela": {
        "goles_favor": 12, "goles_contra": 15, "partidos": 15, "corners_favor": 4.0, "tarjetas_recibidas": 2.2, "racha": 1.0, "confederacion": "CONMEBOL",
        "goleadores": [{"nombre": "Salomón Rondón", "cuota_goles": 0.50}, {"nombre": "Yeferson Soteldo", "cuota_goles": 0.20}]
    },
    
    # --- UEFA ---
    "Francia": {
        "goles_favor": 29, "goles_contra": 6, "partidos": 12, "corners_favor": 6.3, "tarjetas_recibidas": 1.2, "racha": 1.1, "confederacion": "UEFA",
        "goleadores": [{"nombre": "Kylian Mbappé", "cuota_goles": 0.45}, {"nombre": "Antoine Griezmann", "cuota_goles": 0.25}]
    },
    "Inglaterra": {
        "goles_favor": 26, "goles_contra": 5, "partidos": 12, "corners_favor": 6.1, "tarjetas_recibidas": 1.3, "racha": 1.0, "confederacion": "UEFA",
        "goleadores": [{"nombre": "Harry Kane", "cuota_goles": 0.45}, {"nombre": "Jude Bellingham", "cuota_goles": 0.25}]
    },
    "España": {
        "goles_favor": 28, "goles_contra": 7, "partidos": 12, "corners_favor": 6.6, "tarjetas_recibidas": 1.5, "racha": 1.1, "confederacion": "UEFA",
        "goleadores": [{"nombre": "Álvaro Morata", "cuota_goles": 0.35}, {"nombre": "Lamine Yamal", "cuota_goles": 0.20}]
    },
    "Portugal": {
        "goles_favor": 36, "goles_contra": 9, "partidos": 12, "corners_favor": 6.4, "tarjetas_recibidas": 1.4, "racha": 1.0, "confederacion": "UEFA",
        "goleadores": [{"nombre": "Cristiano Ronaldo", "cuota_goles": 0.40}, {"nombre": "Bruno Fernandes", "cuota_goles": 0.25}]
    },
    "Alemania": {
        "goles_favor": 24, "goles_contra": 14, "partidos": 12, "corners_favor": 5.9, "tarjetas_recibidas": 1.6, "racha": 1.0, "confederacion": "UEFA",
        "goleadores": [{"nombre": "Kai Havertz", "cuota_goles": 0.30}, {"nombre": "Niclas Füllkrug", "cuota_goles": 0.30}]
    },
    "Países Bajos": {
        "goles_favor": 23, "goles_contra": 11, "partidos": 12, "corners_favor": 5.7, "tarjetas_recibidas": 1.7, "racha": 1.0, "confederacion": "UEFA",
        "goleadores": [{"nombre": "Memphis Depay", "cuota_goles": 0.35}, {"nombre": "Cody Gakpo", "cuota_goles": 0.30}]
    },
    "Italia": {
        "goles_favor": 19, "goles_contra": 9, "partidos": 12, "corners_favor": 5.3, "tarjetas_recibidas": 1.8, "racha": 0.9, "confederacion": "UEFA",
        "goleadores": [{"nombre": "Mateo Retegui", "cuota_goles": 0.35}, {"nombre": "Federico Chiesa", "cuota_goles": 0.25}]
    },
    "Bélgica": {
        "goles_favor": 22, "goles_contra": 10, "partidos": 12, "corners_favor": 5.6, "tarjetas_recibidas": 1.5, "racha": 0.9, "confederacion": "UEFA",
        "goleadores": [{"nombre": "Romelu Lukaku", "cuota_goles": 0.45}, {"nombre": "Kevin De Bruyne", "cuota_goles": 0.20}]
    },
    "Croacia": {
        "goles_favor": 17, "goles_contra": 11, "partidos": 12, "corners_favor": 5.0, "tarjetas_recibidas": 1.6, "racha": 1.0, "confederacion": "UEFA",
        "goleadores": [{"nombre": "Andrej Kramarić", "cuota_goles": 0.35}, {"nombre": "Luka Modrić", "cuota_goles": 0.20}]
    },
    "Suiza": {
        "goles_favor": 18, "goles_contra": 13, "partidos": 12, "corners_favor": 4.9, "tarjetas_recibidas": 1.9, "racha": 1.0, "confederacion": "UEFA",
        "goleadores": [{"nombre": "Breel Embolo", "cuota_goles": 0.35}, {"nombre": "Zeki Amdouni", "cuota_goles": 0.25}]
    },
    "Dinamarca": {
        "goles_favor": 19, "goles_contra": 12, "partidos": 12, "corners_favor": 5.4, "tarjetas_recibidas": 1.4, "racha": 1.0, "confederacion": "UEFA",
        "goleadores": [{"nombre": "Rasmus Højlund", "cuota_goles": 0.40}, {"nombre": "Christian Eriksen", "cuota_goles": 0.20}]
    },
    "Ucrania": {
        "goles_favor": 15, "goles_contra": 13, "partidos": 12, "corners_favor": 4.8, "tarjetas_recibidas": 1.8, "racha": 1.0, "confederacion": "UEFA",
        "goleadores": [{"nombre": "Artem Dovbyk", "cuota_goles": 0.40}, {"nombre": "Mykhailo Mudryk", "cuota_goles": 0.20}]
    },
    "Polonia": {
        "goles_favor": 16, "goles_contra": 15, "partidos": 12, "corners_favor": 4.6, "tarjetas_recibidas": 2.0, "racha": 0.9, "confederacion": "UEFA",
        "goleadores": [{"nombre": "Robert Lewandowski", "cuota_goles": 0.50}, {"nombre": "Karol Świderski", "cuota_goles": 0.20}]
    },
    "Suecia": {
        "goles_favor": 18, "goles_contra": 14, "partidos": 12, "corners_favor": 5.2, "tarjetas_recibidas": 1.7, "racha": 1.0, "confederacion": "UEFA",
        "goleadores": [{"nombre": "Viktor Gyökeres", "cuota_goles": 0.40}, {"nombre": "Alexander Isak", "cuota_goles": 0.30}]
    },
    "Austria": {
        "goles_favor": 20, "goles_contra": 12, "partidos": 12, "corners_favor": 5.1, "tarjetas_recibidas": 2.1, "racha": 1.1, "confederacion": "UEFA",
        "goleadores": [{"nombre": "Michael Gregoritsch", "cuota_goles": 0.35}, {"nombre": "Marcel Sabitzer", "cuota_goles": 0.25}]
    },
    "Turquía": {
        "goles_favor": 17, "goles_contra": 16, "partidos": 12, "corners_favor": 5.0, "tarjetas_recibidas": 2.4, "racha": 1.0, "confederacion": "UEFA",
        "goleadores": [{"nombre": "Barış Alper Yılmaz", "cuota_goles": 0.30}, {"nombre": "Arda Güler", "cuota_goles": 0.25}]
    },

    # --- CONCACAF (Anfitriones) ---
    "Estados Unidos": {
        "goles_favor": 22, "goles_contra": 11, "partidos": 12, "corners_favor": 5.3, "tarjetas_recibidas": 1.8, "racha": 1.0, "confederacion": "CONCACAF",
        "goleadores": [{"nombre": "Christian Pulisic", "cuota_goles": 0.35}, {"nombre": "Folarin Balogun", "cuota_goles": 0.30}]
    },
    "México": {
        "goles_favor": 17, "goles_contra": 12, "partidos": 12, "corners_favor": 4.9, "tarjetas_recibidas": 2.1, "racha": 1.0, "confederacion": "CONCACAF",
        "goleadores": [{"nombre": "Santiago Giménez", "cuota_goles": 0.40}, {"nombre": "Henry Martín", "cuota_goles": 0.25}]
    },
    "Canadá": {
        "goles_favor": 19, "goles_contra": 14, "partidos": 12, "corners_favor": 5.0, "tarjetas_recibidas": 1.9, "racha": 1.1, "confederacion": "CONCACAF",
        "goleadores": [{"nombre": "Jonathan David", "cuota_goles": 0.40}, {"nombre": "Cyle Larin", "cuota_goles": 0.30}]
    },
    "Panamá": {
        "goles_favor": 16, "goles_contra": 13, "partidos": 11, "corners_favor": 4.5, "tarjetas_recibidas": 2.2, "racha": 1.0, "confederacion": "CONCACAF",
        "goleadores": [{"nombre": "José Fajardo", "cuota_goles": 0.35}, {"nombre": "Ismael Díaz", "cuota_goles": 0.25}]
    },
    "Costa Rica": {
        "goles_favor": 13, "goles_contra": 14, "partidos": 11, "corners_favor": 4.1, "tarjetas_recibidas": 2.3, "racha": 0.9, "confederacion": "CONCACAF",
        "goleadores": [{"nombre": "Manfred Ugalde", "cuota_goles": 0.40}, {"nombre": "Joel Campbell", "cuota_goles": 0.20}]
    },
    "Jamaica": {
        "goles_favor": 12, "goles_contra": 13, "partidos": 10, "corners_favor": 4.3, "tarjetas_recibidas": 2.0, "racha": 1.0, "confederacion": "CONCACAF",
        "goleadores": [{"nombre": "Michail Antonio", "cuota_goles": 0.40}, {"nombre": "Shamar Nicholson", "cuota_goles": 0.30}]
    },

    # --- CAF ---
    "Marruecos": {
        "goles_favor": 20, "goles_contra": 6, "partidos": 11, "corners_favor": 5.5, "tarjetas_recibidas": 1.5, "racha": 1.1, "confederacion": "CAF",
        "goleadores": [{"nombre": "Youssef En-Nesyri", "cuota_goles": 0.40}, {"nombre": "Hakim Ziyech", "cuota_goles": 0.25}]
    },
    "Senegal": {
        "goles_favor": 19, "goles_contra": 8, "partidos": 11, "corners_favor": 5.2, "tarjetas_recibidas": 1.7, "racha": 1.0, "confederacion": "CAF",
        "goleadores": [{"nombre": "Sadio Mané", "cuota_goles": 0.35}, {"nombre": "Nicolas Jackson", "cuota_goles": 0.30}]
    },
    "Túnez": {
        "goles_favor": 13, "goles_contra": 9, "partidos": 11, "corners_favor": 4.4, "tarjetas_recibidas": 1.8, "racha": 0.9, "confederacion": "CAF",
        "goleadores": [{"nombre": "Youssef Msakni", "cuota_goles": 0.35}, {"nombre": "Haythem Jouini", "cuota_goles": 0.25}]
    },
    "Argelia": {
        "goles_favor": 16, "goles_contra": 11, "partidos": 11, "corners_favor": 4.8, "tarjetas_recibidas": 2.0, "racha": 1.0, "confederacion": "CAF",
        "goleadores": [{"nombre": "Baghdad Bounedjah", "cuota_goles": 0.35}, {"nombre": "Riyad Mahrez", "cuota_goles": 0.25}]
    },
    "Egipto": {
        "goles_favor": 17, "goles_contra": 10, "partidos": 11, "corners_favor": 4.7, "tarjetas_recibidas": 1.9, "racha": 1.0, "confederacion": "CAF",
        "goleadores": [{"nombre": "Mohamed Salah", "cuota_goles": 0.50}, {"nombre": "Mostafa Mohamed", "cuota_goles": 0.30}]
    },
    "Nigeria": {
        "goles_favor": 18, "goles_contra": 13, "partidos": 11, "corners_favor": 5.1, "tarjetas_recibidas": 1.8, "racha": 1.0, "confederacion": "CAF",
        "goleadores": [{"nombre": "Victor Osimhen", "cuota_goles": 0.45}, {"nombre": "Ademola Lookman", "cuota_goles": 0.25}]
    },
    "Camerún": {
        "goles_favor": 14, "goles_contra": 12, "partidos": 11, "corners_favor": 4.6, "tarjetas_recibidas": 2.1, "racha": 0.9, "confederacion": "CAF",
        "goleadores": [{"nombre": "Vincent Aboubakar", "cuota_goles": 0.40}, {"nombre": "Karl Toko Ekambi", "cuota_goles": 0.25}]
    },
    "Costa de Marfil": {
        "goles_favor": 17, "goles_contra": 10, "partidos": 11, "corners_favor": 5.0, "tarjetas_recibidas": 1.9, "racha": 1.1, "confederacion": "CAF",
        "goleadores": [{"nombre": "Sébastien Haller", "cuota_goles": 0.40}, {"nombre": "Simon Adingra", "cuota_goles": 0.25}]
    },
    "Ghana": {
        "goles_favor": 13, "goles_contra": 14, "partidos": 11, "corners_favor": 4.5, "tarjetas_recibidas": 2.2, "racha": 0.9, "confederacion": "CAF",
        "goleadores": [{"nombre": "Iñaki Williams", "cuota_goles": 0.35}, {"nombre": "Mohammed Kudus", "cuota_goles": 0.30}]
    },
    "Sudáfrica": {
        "goles_favor": 12, "goles_contra": 12, "partidos": 11, "corners_favor": 4.2, "tarjetas_recibidas": 1.7, "racha": 1.0, "confederacion": "CAF",
        "goleadores": [{"nombre": "Evidence Makgopa", "cuota_goles": 0.35}, {"nombre": "Percy Tau", "cuota_goles": 0.30}]
    },

    # --- AFC ---
    "Japón": {
        "goles_favor": 31, "goles_contra": 9, "partidos": 13, "corners_favor": 5.9, "tarjetas_recibidas": 1.3, "racha": 1.1, "confederacion": "AFC",
        "goleadores": [{"nombre": "Ayase Ueda", "cuota_goles": 0.40}, {"nombre": "Takumi Minamino", "cuota_goles": 0.25}]
    },
    "Corea del Sur": {
        "goles_favor": 26, "goles_contra": 11, "partidos": 13, "corners_favor": 5.5, "tarjetas_recibidas": 1.6, "racha": 1.0, "confederacion": "AFC",
        "goleadores": [{"nombre": "Son Heung-min", "cuota_goles": 0.45}, {"nombre": "Hwang Hee-chan", "cuota_goles": 0.25}]
    },
    "Irán": {
        "goles_favor": 22, "goles_contra": 10, "partidos": 13, "corners_favor": 4.9, "tarjetas_recibidas": 2.1, "racha": 1.0, "confederacion": "AFC",
        "goleadores": [{"nombre": "Mehdi Taremi", "cuota_goles": 0.40}, {"nombre": "Sardar Azmoun", "cuota_goles": 0.35}]
    },
    "Australia": {
        "goles_favor": 20, "goles_contra": 11, "partidos": 13, "corners_favor": 5.4, "tarjetas_recibidas": 1.7, "racha": 1.0, "confederacion": "AFC",
        "goleadores": [{"nombre": "Mitchell Duke", "cuota_goles": 0.30}, {"nombre": "Craig Goodwin", "cuota_goles": 0.25}]
    },
    "Arabia Saudita": {
        "goles_favor": 16, "goles_contra": 14, "partidos": 13, "corners_favor": 4.6, "tarjetas_recibidas": 2.3, "racha": 0.9, "confederacion": "AFC",
        "goleadores": [{"nombre": "Salem Al-Dawsari", "cuota_goles": 0.40}, {"nombre": "Firas Al-Buraikan", "cuota_goles": 0.30}]
    },
    "Qatar": {
        "goles_favor": 18, "goles_contra": 16, "partidos": 13, "corners_favor": 4.4, "tarjetas_recibidas": 2.2, "racha": 0.9, "confederacion": "AFC",
        "goleadores": [{"nombre": "Akram Afif", "cuota_goles": 0.45}, {"nombre": "Almoez Ali", "cuota_goles": 0.35}]
    },
    "Irak": {
        "goles_favor": 15, "goles_contra": 14, "partidos": 12, "corners_favor": 4.5, "tarjetas_recibidas": 2.4, "racha": 1.0, "confederacion": "AFC",
        "goleadores": [{"nombre": "Aymen Hussein", "cuota_goles": 0.50}, {"nombre": "Ali Jasim", "cuota_goles": 0.20}]
    },
    "Emiratos Árabes": {
        "goles_favor": 13, "goles_contra": 16, "partidos": 12, "corners_favor": 4.2, "tarjetas_recibidas": 2.1, "racha": 0.9, "confederacion": "AFC",
        "goleadores": [{"nombre": "Fabio Lima", "cuota_goles": 0.35}, {"nombre": "Caio Canedo", "cuota_goles": 0.25}]
    },

    # --- OFC ---
    "Nueva Zelanda": {
        "goles_favor": 14, "goles_contra": 17, "partidos": 10, "corners_favor": 4.1, "tarjetas_recibidas": 1.9, "racha": 1.0, "confederacion": "OFC",
        "goleadores": [{"nombre": "Chris Wood", "cuota_goles": 0.55}, {"nombre": "Ben Waine", "cuota_goles": 0.20}]
    }
}

class ConsultaPartido(BaseModel):
    local: str
    visitante: str

@app.get("/api/equipos")
def obtener_equipos():
    return sorted(list(HISTORICO_EQUIPOS.keys()))

@app.post("/api/pronostico")
def calcular_pronostico(partido: ConsultaPartido):
    loc = partido.local
    vis = partido.visitante

    if loc not in HISTORICO_EQUIPOS or vis not in HISTORICO_EQUIPOS:
        raise HTTPException(status_code=404, detail="Equipo no registrado.")
    if loc == vis:
        raise HTTPException(status_code=400, detail="No pueden jugar el mismo equipo.")

    # 1. PROMEDIOS GLOBALES BASE
    total_goles_favor = sum(e["goles_favor"] for e in HISTORICO_EQUIPOS.values())
    total_partidos = sum(e["partidos"] for e in HISTORICO_EQUIPOS.values())
    promedio_goles_global = total_goles_favor / total_partidos

    # 2. RENDIMIENTOS HISTÓRICOS
    goles_f_local = HISTORICO_EQUIPOS[loc]["goles_favor"] / HISTORICO_EQUIPOS[loc]["partidos"]
    goles_c_local = HISTORICO_EQUIPOS[loc]["goles_contra"] / HISTORICO_EQUIPOS[loc]["partidos"]
    goles_f_vis = HISTORICO_EQUIPOS[vis]["goles_favor"] / HISTORICO_EQUIPOS[vis]["partidos"]
    goles_c_vis = HISTORICO_EQUIPOS[vis]["goles_contra"] / HISTORICO_EQUIPOS[vis]["partidos"]

    # 3. FUERZAS RELATIVAS INICIALES
    fa_local = goles_f_local / promedio_goles_global
    fd_local = goles_c_local / promedio_goles_global
    fa_vis = goles_f_vis / promedio_goles_global
    fd_vis = goles_c_vis / promedio_goles_global

    # --- FACTORES AVANZADOS (Contexto Real) ---
    # Multiplicador por Racha de forma
    fa_local *= HISTORICO_EQUIPOS[loc]["racha"]
    fa_vis *= HISTORICO_EQUIPOS[vis]["racha"]
    if HISTORICO_EQUIPOS[loc]["racha"] < 1.0: fd_local *= 1.1
    if HISTORICO_EQUIPOS[vis]["racha"] < 1.0: fd_vis *= 1.1

    # Bono Geográfico (CONCACAF Anfitriona)
    if HISTORICO_EQUIPOS[loc]["confederacion"] == "CONCACAF":
        fa_local *= 1.10
        fd_local *= 0.95
    if HISTORICO_EQUIPOS[vis]["confederacion"] == "CONCACAF":
        fa_vis *= 1.10
        fd_vis *= 0.95

    # 4. GOLES ESPERADOS AJUSTADOS (Lambdas)
    lambda_local = fa_local * fd_vis * promedio_goles_global
    lambda_visitante = fa_vis * fd_local * promedio_goles_global

    # 5. MATRIZ DE POISSON PARA EL 1X2
    max_goles = 6
    matriz_prob = np.zeros((max_goles, max_goles))
    for i in range(max_goles):
        for j in range(max_goles):
            matriz_prob[i, j] = poisson.pmf(i, lambda_local) * poisson.pmf(j, lambda_visitante)

    prob_gana_local = float(np.sum(np.tril(matriz_prob, -1)))
    prob_empate = float(np.sum(np.diag(matriz_prob)))
    prob_gana_visitante = float(np.sum(np.triu(matriz_prob, 1)))

    # 6. CÁLCULO DE MERCADOS SECUNDARIOS (Córners y Tarjetas)
    corners_esperados = HISTORICO_EQUIPOS[loc]["corners_favor"] + HISTORICO_EQUIPOS[vis]["corners_favor"]
    prob_mas_8_5_corners = float(1.0 - poisson.cdf(8, corners_esperados))

    tarjetas_esperadas = HISTORICO_EQUIPOS[loc]["tarjetas_recibidas"] + HISTORICO_EQUIPOS[vis]["tarjetas_recibidas"]
    if abs(prob_gana_local - prob_gana_visitante) < 0.15:
        tarjetas_esperadas *= 1.15  # Más tensión si el partido es muy cerrado
    prob_mas_3_5_tarjetas = float(1.0 - poisson.cdf(3, tarjetas_esperadas))

    # 7. RECOMENDACIONES DE APUESTA
    recomendaciones = []
    if prob_gana_local > 0.48:
        recomendaciones.append({"mercado": "Resultado Final (1X2)", "apuesta": f"Gana {loc}", "porcentaje": round(prob_gana_local * 100, 1), "confianza": "Alta" if prob_gana_local > 0.6 else "Media"})
    elif prob_gana_visitante > 0.48:
        recomendaciones.append({"mercado": "Resultado Final (1X2)", "apuesta": f"Gana {vis}", "porcentaje": round(prob_gana_visitante * 100, 1), "confianza": "Alta" if prob_gana_visitante > 0.6 else "Media"})
    else:
        ventaja = loc if prob_gana_local >= prob_gana_visitante else vis
        recomendaciones.append({"mercado": "Doble Oportunidad", "apuesta": f"{ventaja} o Empate", "porcentaje": round((max(prob_gana_local, prob_gana_visitante) + prob_empate) * 100, 1), "confianza": "Media"})

    recomendaciones.append({
        "mercado": "Tiros de Esquina", "apuesta": "Más de 8.5 Córners",
        "porcentaje": round(prob_mas_8_5_corners * 100, 1), "confianza": "Alta" if prob_mas_8_5_corners > 0.65 else "Media"
    })

    recomendaciones.append({
        "mercado": "Tarjetas en el Partido", "apuesta": "Más de 3.5 Tarjetas",
        "porcentaje": round(prob_mas_3_5_tarjetas * 100, 1), "confianza": "Alta" if prob_mas_3_5_tarjetas > 0.65 else "Media"
    })

    # 8. GOLEADORES PROBABLES
    goleadores_probables = []
    for jugador in HISTORICO_EQUIPOS[loc]["goleadores"]:
        prob_anotar = float(1.0 - poisson.pmf(0, lambda_local * jugador["cuota_goles"]))
        goleadores_probables.append({"nombre": jugador["nombre"], "equipo": loc, "porcentaje": round(prob_anotar * 100, 1)})

    for jugador in HISTORICO_EQUIPOS[vis]["goleadores"]:
        prob_anotar = float(1.0 - poisson.pmf(0, lambda_visitante * jugador["cuota_goles"]))
        goleadores_probables.append({"nombre": jugador["nombre"], "equipo": vis, "porcentaje": round(prob_anotar * 100, 1)})

    goleadores_probables = sorted(goleadores_probables, key=lambda k: k['porcentaje'], reverse=True)

    # 9. GENERADOR DE TEXTO ANALÍTICO EDITORIAL
    goleador_top = goleadores_probables[0]["nombre"] if goleadores_probables else "un atacante clave"
    
    if lambda_local + lambda_visitante > 2.8:
        argumento_goles = "Se proyecta una dinámica de juego abierta y vertical, propicia para un marcador abultado."
    else:
        argumento_goles = "Las pizarras tácticas sugieren un bloque defensivo cerrado, con transiciones lentas y pocas concesiones."

    if HISTORICO_EQUIPOS[loc]["confederacion"] == "CONCACAF":
        argumento_contexto = f"{loc} aprovechará firmemente el factor de localía continental y el soporte de las gradas en Norteamérica."
    elif HISTORICO_EQUIPOS[loc]["racha"] > 1.0:
        argumento_contexto = f"{loc} arranca con una inercia ganadora impecable, lo que le otorga una ventaja psicológica notable."
    else:
        argumento_contexto = "Un emparejamiento táctico de alta complejidad donde los pequeños detalles estratégicos definirán el rumbo."

    resumen_experto = (
        f"Análisis del Duelo: {loc} se mide ante {vis} en un escenario de alta exigencia. "
        f"{argumento_contexto} {argumento_goles} "
        f"En el mercado de jugadores, la mirada está fija sobre {goleador_top}, quien cuenta con las mejores métricas de finalización proyectadas para este emparejamiento."
    )

    return {
        "partido": f"{loc} vs {vis}",
        "probabilidades_base": {
            "gana_local": round(prob_gana_local * 100, 1),
            "empate": round(prob_empate * 100, 1),
            "gana_visitante": round(prob_gana_visitante * 100, 1)
        },
        "mejores_apuestas": recomendaciones,
        "goleadores_sugeridos": goleadores_probables[:2],
        "resumen_experto": resumen_experto
    }