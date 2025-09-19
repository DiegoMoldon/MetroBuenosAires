import json #Importar libreria json
import math #Importar libreria math
import heapq #Importar libreria heapq

VELOCIDAD_MEDIA_METRO = 25 #km/h
VELOCIDAD_MEDIA_ANDANDO = 5 #km/h

# Función para calcular la distancia Haversine entre dos puntos geográficos mediante sus coordenadas.
def haversine(lat1, lon1, lat2, lon2):
    R = 6371  # Radio de la Tierra en kilómetros
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat / 2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

# Cargar los datos del json
def cargar_json(path):
    with open(path, "r", encoding="utf-8") as file:
        lines = json.load(file)
    return lines
    
data = cargar_json("estaciones.json")

estaciones = {}
for linea in data["lineas"]:
    for estacion in linea["estaciones"]:
        nombre = estacion["nombre"]
        coord = (estacion["Lat"], estacion["Lon"])
        estaciones[nombre] = coord

transbordos = []
for transbordo in data["transbordos"]:
    origen = transbordo["origen"]
    destino = transbordo["destino"]
    linea_origen = transbordo["linea_origen"]
    linea_destino = transbordo["linea_destino"]
    transbordos.append({
        "origen": origen,
        "destino": destino,
        "linea_origen": linea_origen,
        "linea_destino": linea_destino
    })

#Algoritmo A*
def a_estrella(inicio, destino, estaciones, conexiones, transbordos):
    abiertos = []
    heapq.heappush(abiertos, (0, inicio))  # (costo_total, nodo_actual)
    costos_acumulados = {inicio: 0}  # g(n)
    padres = {inicio: None}

    # Heurística
    def heuristica(estacion_actual, destino):
        lat1, lon1 = estaciones[estacion_actual]
        lat2, lon2 = estaciones[destino]
        return haversine(lat1, lon1, lat2, lon2) / (VELOCIDAD_MEDIA_METRO / 60)

    while abiertos:
        _, nodo_actual = heapq.heappop(abiertos)

        # Si llegamos al destino, reconstruir el camino
        if nodo_actual == destino:
            camino = []
            while nodo_actual is not None:
                camino.append(nodo_actual)
                nodo_actual = padres[nodo_actual]
            return camino[::-1], costos_acumulados[destino]
            
        for vecino, tiempo in conexiones[nodo_actual]:
            nuevo_costo = costos_acumulados[nodo_actual] + tiempo
            if vecino not in costos_acumulados or nuevo_costo < costos_acumulados[vecino]:
                costos_acumulados[vecino] = nuevo_costo
                costo_total = nuevo_costo + heuristica(vecino, destino)
                heapq.heappush(abiertos, (costo_total, vecino))
                padres[vecino] = nodo_actual

    return None, float('inf')

# Crear el grafo y el tiempo es el peso
conexiones = {estacion: [] for estacion in estaciones}


# Calcular la distancia entre todas las estaciones conectadas
for linea in data["lineas"]:
    for i in range(len(linea["estaciones"]) - 1):
        estacion1 = linea["estaciones"][i]["nombre"]
        estacion2 = linea["estaciones"][i + 1]["nombre"]
        lat1, lon1 = estaciones[estacion1]
        lat2, lon2 = estaciones[estacion2]
        distancia = haversine(lat1, lon1, lat2, lon2)
        tiempo = distancia / (VELOCIDAD_MEDIA_METRO/60)  # Convertir a m/s y dividir por VELOCIDAD_MEDIA
        conexiones[estacion1].append((estacion2, tiempo))
        conexiones[estacion2].append((estacion1, tiempo))

#Calcular la  distancia entre las estaciones con transbordos
for transbordo in transbordos:
    origen = transbordo["origen"]
    destino = transbordo["destino"]
    lat1, lon1 = estaciones[origen]
    lat2, lon2 = estaciones[destino]
    
    distancia = haversine(lat1, lon1, lat2, lon2)
    tiempo = distancia / (VELOCIDAD_MEDIA_ANDANDO/60)
    minutos = int(tiempo)  # Parte entera en minutos
    segundos = int((tiempo - minutos) * 60)  # Parte decimal convertida a segundos
    conexiones[origen].append((destino, tiempo))
    conexiones[destino].append((origen, tiempo))
    