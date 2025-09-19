import tkinter as tk #Importar la libreria tkinter
from tkinter import Canvas, ttk 
import json #Importar la libreria json
import distancia #Importar la clase distancia
from PIL import Image, ImageTk  #Importar la libreria PIL 

# Colores del Modo Día y Modo Noche
LIGHT_MODE = {
    "background": "#FFFFFF",
    "text": "#000000",
    "line_colors": {
        "A": "#07d5f2",
        "B": "#FF0000",
        "C": "#0000FF",
        "D": "#008C00",
        "E": "#7A00C9",
    },
}

DARK_MODE = {
    "background": "#1E1E1E",
    "text": "#C8C8C8",
    "line_colors": {
        "A": "#55E9F8",
        "B": "#FF6464",
        "C": "#4395FF",
        "D": "#47D64B",
        "E": "#C770FF",
    },
}

current_mode = LIGHT_MODE
is_dark_mode = False
origin_station = None
destination_station = None
time_text = ""
distance_text = ""
optimal_route_text = ""
route_stations = []  

# Ajustar el tamano de la ventana
MAP_WIDTH = 900
MAP_HEIGHT = 700

# Cargar líneas y estaciones del .json
def load_lines(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        lines = json.load(file)
    return lines["lineas"]

lines = load_lines("estaciones.json")

def get_all_stations():
    stations = []
    for line in lines:
        stations.extend(line["estaciones"])
    return stations


all_stations = get_all_stations()

def scale_coordinates(x, y, width=900, height=900):
    return x * MAP_WIDTH / width, y * MAP_HEIGHT / height

# Implementacion del Algoritmo A* en la interfaz
def calculate_time_distance():
    global time_text, distance_text, optimal_route_text, route_stations
    if origin_station and destination_station:
        ruta, tiempo = distancia.a_estrella(
            origin_station['nombre'], destination_station['nombre'],
            distancia.estaciones, distancia.conexiones, distancia.transbordos
        )

        if ruta:
            route_stations = ruta
            recorrido = " -> ".join(route_stations)
            distancia_total = 0.0

            for i in range(len(route_stations) - 1):
                estacion1 = route_stations[i]
                estacion2 = route_stations[i + 1]
                coord1 = distancia.estaciones[estacion1]
                coord2 = distancia.estaciones[estacion2]
                distancia_total += distancia.haversine(coord1[0], coord1[1], coord2[0], coord2[1])

            time_text = f"Tiempo estimado: {int(tiempo)} minutos y {int((tiempo - int(tiempo)) * 60)} segundos"
            distance_text = f"Distancia total: {distancia_total:.2f} km"
            optimal_route_text = f"Recorrido: {recorrido}"

        else:
            time_text = "No se pudo encontrar una ruta."
            distance_text = ""
            optimal_route_text = ""
        
        update_info_text()
        update_map()

# Resetear los textos y la ruta
def reset_route():
    global origin_station, destination_station, time_text, distance_text, optimal_route_text, route_stations

    origin_station = None
    destination_station = None
    time_text = ""
    distance_text = ""
    optimal_route_text = ""
    route_stations = []

    origin_combo.set("Seleccionar origen")
    destination_combo.set("Seleccionar destino")
    update_info_text()  
    update_map()


def update_info_text():
    info_label.config(
        text=f"Origen: {origin_station['nombre'] if origin_station else 'N/A'}\n"
            f"Destino: {destination_station['nombre'] if destination_station else 'N/A'}\n\n"
            f"{time_text}\n\n{distance_text}\n\n{optimal_route_text}"
    )

# Cambiar modo (día/noche)
def toggle_mode():
    global is_dark_mode, current_mode
    is_dark_mode = not is_dark_mode
    current_mode = DARK_MODE if is_dark_mode else LIGHT_MODE
    canvas.config(bg=current_mode["background"])
    update_map()

# Pintar los transbordos en el mapa
def draw_transfers():
    for transfer in distancia.transbordos:
        origen = None
        destino = None
        for line in lines:
            for station in line["estaciones"]:
                if station["nombre"] == transfer["origen"]:
                    origen = station
                if station["nombre"] == transfer["destino"]:
                    destino = station

        if origen and destino:
            x1, y1 = scale_coordinates(origen["x"], origen["y"])
            x2, y2 = scale_coordinates(destino["x"], destino["y"])

            # Dibujar la conexión de transbordo
            if current_mode["background"] == "#1E1E1E":
                canvas.create_line(x1, y1, x2, y2, fill="#AFAFAF", width=4)
            else:
                canvas.create_line(x1, y1, x2, y2, fill="BLACK", width=4)

            # Resaltar las estaciones de transbordo solo si están en la ruta
            if origen["nombre"] in route_stations and destino["nombre"] in route_stations:
                if current_mode["background"] == "#1E1E1E":
                    canvas.create_oval(x1 - 10, y1 - 10, x1 + 10, y1 + 10, fill="black", outline="white")
                    canvas.create_oval(x2 - 10, y2 - 10, x2 + 10, y2 + 10, fill="black", outline="white")
                else:
                    canvas.create_oval(x1 - 10, y1 - 10, x1 + 10, y1 + 10, fill="white", outline="black")
                    canvas.create_oval(x2 - 10, y2 - 10, x2 + 10, y2 + 10, fill="white", outline="black")



# Dibujar mapa
def update_map():
    canvas.delete("all")
    draw_transfers()

    # Dibujar líneas
    for line in lines:
        color = current_mode["line_colors"].get(line["linea"], "#000000")
        estaciones = line["estaciones"]

        for i in range(len(estaciones) - 1):
            x1, y1 = scale_coordinates(estaciones[i]["x"], estaciones[i]["y"])
            x2, y2 = scale_coordinates(estaciones[i + 1]["x"], estaciones[i + 1]["y"])

            # Resaltar conexiones si están en la ruta óptima
            if (estaciones[i]["nombre"] in route_stations and
                estaciones[i + 1]["nombre"] in route_stations):
                if current_mode["background"] == "#1E1E1E":
                    canvas.create_line(x1, y1, x2, y2, fill="white", width=6)
                else:
                    canvas.create_line(x1, y1, x2, y2, fill="orange", width=6)
            else:
                canvas.create_line(x1, y1, x2, y2, fill=color, width=4)

        # Dibujar estaciones
        for station in estaciones:
            x, y = scale_coordinates(station["x"], station["y"])
            fill_color = color if station["nombre"] not in distancia.transbordos else "#FFFFFF"
            outline_color = "#000000" if station["nombre"] in distancia.transbordos else color

            canvas.create_oval(x - 5, y - 5, x + 5, y + 5, fill=fill_color, outline=outline_color)

            # Colocar nombres usando las coordenadas de xNom y yNom del .json
            x_nom = station["xNom"]
            y_nom = station["yNom"]
            x_text, y_text = scale_coordinates(x_nom, y_nom)
            canvas.create_text(x_text, y_text + 10, text=station["nombre"], fill = fill_color, anchor="n", font=("Helvetica", 8))

    if origin_station:
        x, y = scale_coordinates(origin_station["x"], origin_station["y"])
        if current_mode["background"] == "#1E1E1E":
            canvas.create_oval(x - 7, y - 7, x + 7, y + 7, fill="#008607", outline="white")
        else:
            canvas.create_oval(x - 7, y - 7, x + 7, y + 7, fill="#58ff23", outline="black")
    if destination_station:
        x, y = scale_coordinates(destination_station["x"], destination_station["y"])
        if current_mode["background"] == "#1E1E1E":
            canvas.create_oval(x - 7, y - 7, x + 7, y + 7, fill="#ffca7b", outline="white")
        else:      
            canvas.create_oval(x - 7, y - 7, x + 7, y + 7, fill="#ffca7b", outline="black")

def on_canvas_click(event):
    global origin_station, destination_station
    clicked_station = None

    for line in lines:
        for station in line["estaciones"]:
            x, y = scale_coordinates(station["x"], station["y"])
            if (x - event.x) ** 2 + (y - event.y) ** 2 <= 100:
                clicked_station = station
                break

    if clicked_station:
        if origin_station is None:
            origin_station = clicked_station
            origin_combo.set(origin_station["nombre"])
        elif destination_station is None:
            destination_station = clicked_station
            destination_combo.set(destination_station["nombre"]) 
        else:
            origin_station = clicked_station
            destination_station = None
            origin_combo.set(origin_station["nombre"])
            destination_combo.set("")

        update_info_text()
        update_map()

# Seleccionar origen
def on_origin_select(event):
    global origin_station
    selected_station = origin_combo.get()
    for station in all_stations:
        if station["nombre"] == selected_station:
            origin_station = station
            update_info_text()
            update_map()
            break

# Seleccionar destino
def on_destination_select(event):
    global destination_station
    selected_station = destination_combo.get()
    for station in all_stations:
        if station["nombre"] == selected_station:
            destination_station = station
            update_info_text()
            update_map()
            break

# Salir de pantalla completa
def exit_fullscreen(event=None):
    root.attributes("-fullscreen", False)


# Crear pantalla principal
root = tk.Tk()
root.title("Metro de Buenos Aires")
root.geometry(f"{MAP_WIDTH + 300}x{MAP_HEIGHT}+{root.winfo_screenwidth()//2 - (MAP_WIDTH + 300)//2}+{root.winfo_screenheight()//2 - MAP_HEIGHT//2}")

# Activar pantalla completa
root.attributes("-fullscreen", True)
# Desactivar pantalla completa 'ESC'
root.bind("<Escape>", exit_fullscreen)


notebook = ttk.Notebook(root)
notebook.pack(fill=tk.BOTH, expand=True)

###PESTAÑA MAPA
map_frame = tk.Frame(notebook)
notebook.add(map_frame, text="Mapa")

# Crear panel de botones e informacion
left_frame = tk.Frame(map_frame, width=300, bg="#001755")
left_frame.pack(side=tk.LEFT, fill=tk.Y)
left_frame.pack_propagate(False)

# Crear el título
title_frame = tk.Frame(map_frame, bg="#FFFFFF")
title_frame.pack(side=tk.TOP, fill=tk.X)
title_label = tk.Label(map_frame, text="METRO DE BUENOS AIRES", bg="#FFFFFF", fg="#001755", font=("Helvetica", 16, "bold"), anchor="w")
title_label.pack(side=tk.TOP, padx=10, pady=10)

# Botones
calc_button = tk.Button(left_frame, text="Calcular ruta", command=calculate_time_distance)
calc_button.pack(pady=10, padx=50, fill=tk.X)

reset_button = tk.Button(left_frame, text="Resetear", command=reset_route)  # Botón de reset
reset_button.pack(pady=10, padx=50, fill=tk.X)

mode_button = tk.Button(left_frame, text="Modo Día/Noche", command=toggle_mode, borderwidth=0)
mode_button.pack(pady=10, padx=50, side=tk.BOTTOM, fill=tk.X)

# Seleccionar origen y destino
origin_combo = ttk.Combobox(left_frame, values=sorted([station["nombre"] for station in all_stations]), state="readonly")
origin_combo.bind("<<ComboboxSelected>>", on_origin_select)
origin_combo.set("Seleccionar origen")
origin_combo.pack(pady=10, padx=50, fill=tk.X)

destination_combo = ttk.Combobox(left_frame, values=sorted([station["nombre"] for station in all_stations]), state="readonly")
destination_combo.bind("<<ComboboxSelected>>", on_destination_select)
destination_combo.set("Seleccionar destino")
destination_combo.pack(pady=10, padx=50, fill=tk.X)

# Mostrar informacion
info_label = tk.Label(left_frame, text="", bg="#FFFFFF", anchor="nw", justify=tk.LEFT, wraplength=250)
info_label.pack(pady=8, padx=8, fill=tk.BOTH, expand=True)

canvas = Canvas(map_frame, bg=current_mode["background"], width=MAP_WIDTH, height=MAP_HEIGHT)
canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
canvas.bind("<Button-1>", on_canvas_click)

###PESTAÑA INSTRUCCIONES
instructions_frame = tk.Frame(notebook)
notebook.add(instructions_frame, text="Instrucciones")

title_label = tk.Label(instructions_frame, text="INSTRUCCIONES", bg="#FFFFFF", fg="#001755", font=("Helvetica", 16, "bold"), anchor="w")
title_label.pack(side=tk.TOP, padx=10, pady=10)

instructions_text = """1. Seleccione la estación de origen, haciendo click izquierdo sobre ella o seleccionándola en el desplegable.
2. Seleccione la estación de destino de la misma forma.
3. Pulse el botón de 'Calcular ruta' para obtener la ruta más corta entre las estaciones seleccionadas previamente.
4. A continuación, se mostrará el tiempo estimado entre las estaciones seleccionadas y la ruta más corta.
5. Para volver a seleccionar las estaciones de origen y destino, pulse el botón de 'Resetear' o puede volver al paso 1.
6. Para cerrar la aplicación, pulse la tecla de 'Escape'.

(Opcional) Puede seleccionar, si lo desea, el modo claro/oscuro, con el que se sienta más cómodo para ver el mapa."""

instructions_label = tk.Label(instructions_frame, text=instructions_text, bg="#FFFFFF", anchor="nw", justify=tk.LEFT, font=("Helvetica", 12), wraplength=900)
instructions_label.pack(padx=20, pady=20)


###PESTAÑA CRÉDITOS
creditos_frame = tk.Frame(notebook)
notebook.add(creditos_frame, text="Créditos")

title_label = tk.Label(creditos_frame, text="CRÉDITOS", bg="#FFFFFF", fg="#001755", font=("Helvetica", 16, "bold"), anchor="w")
title_label.pack(side=tk.TOP, padx=10, pady=10)

creditos_text = """Grupo 22

    Autores:
\t Eduardo Cerezo Miguel \t
\t Joel Gálvez Fraile \t
\t Alberto Luque Bernal \t
\t Diego Moldón Canas \t
\t Juan Muñoz Orgaz \t
\t Ignacio Nieto Cassinello\t

Proyecto realizado con TKINTER en PYTHON
"""
creditos_label= tk.Label(creditos_frame, text=creditos_text, bg="#FFFFFF", anchor="nw", justify=tk.LEFT, font=("Helvetica", 14), wraplength=900)
creditos_label.pack(padx=20, pady=20)

# Logo SUBTE
logo1 = Image.open("subte.jpg")
logo1 = logo1.resize((100, 100))
logo1_tk = ImageTk.PhotoImage(logo1)
logo1_label = tk.Label(map_frame, image=logo1_tk, bg="#B0E0E6")
logo1_label.image = logo1_tk
logo1_label.pack(side=tk.BOTTOM, padx=10)

# Logo ETSIINF
logo2 = Image.open("etsiinf.png")
logo2 = logo2.resize((100, 100)) 
logo2_tk = ImageTk.PhotoImage(logo2)
logo2_label = tk.Label(creditos_frame, image=logo2_tk, bg="#B0E0E6")
logo2_label.image = logo2_tk
logo2_label.pack(side=tk.TOP, padx=50, pady=50)

update_map()
root.mainloop()