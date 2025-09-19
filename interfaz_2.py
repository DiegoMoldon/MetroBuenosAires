import tkinter as tk
from tkinter import Canvas, ttk
from PIL import Image, ImageTk
import json
import distancia

# Configuración inicial
LIGHT_MODE = {
    "background": "#FFFFFF",
    "text": "#000000",
    "line_colors": {
        "A": "#00FFFF",  # Cian
        "B": "#FF0000",  # Rojo
        "C": "#0000FF",  # Azul oscuro
        "D": "#008C00",  # Verde
        "E": "#7A00C9",  # Morado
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
optimal_route_text = ""
route_stations = []  # Para almacenar las estaciones de la ruta calculada

# Cargar líneas y estaciones
def load_lines(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        lines = json.load(file)
    return lines["lineas"]

lines = load_lines("estaciones.json")

# Obtener lista de todas las estaciones
def get_all_stations():
    stations = []
    for line in lines:
        stations.extend(line["estaciones"])
    return stations

all_stations = get_all_stations()

# Ajustar el mapa a la ventana
MAP_WIDTH = 900
MAP_HEIGHT = 700
def scale_coordinates(x, y, width=900, height=900):
    return x * MAP_WIDTH / width, y * MAP_HEIGHT / height

# Calcular tiempo de ruta y almacenar las estaciones de la ruta
def calcular_tiempo():
    global time_text, optimal_route_text, route_stations
    if origin_station and destination_station:
        # Obtener estaciones de la ruta y tiempo estimado
        time_list = distancia.set_estaciones(
            origin_station['nombre'], destination_station['nombre']
        )
        route_stations = time_list[:-1]  # Guardamos solo los nombres de las estaciones
        recorrido = " -> ".join(route_stations)
        time_text = f"Tiempo estimado: {int(time_list[-1])} minutos y {int((time_list[-1] - int(time_list[-1])) * 60)} segundos"
        optimal_route_text = f"Recorrido: {recorrido}"
        update_info_text()
        update_map()  # Redibujar el mapa con la ruta resaltada

# Actualizar texto de información
def update_info_text():
    info_label.config(
        text=f"Origen: {origin_station['nombre'] if origin_station else 'N/A'}\n"
            f"Destino: {destination_station['nombre'] if destination_station else 'N/A'}\n"
            f"{time_text}\n{optimal_route_text}"
    )

# Cambiar modo (claro/oscuro)
def toggle_mode():
    global is_dark_mode, current_mode
    is_dark_mode = not is_dark_mode
    current_mode = DARK_MODE if is_dark_mode else LIGHT_MODE
    canvas.config(bg=current_mode["background"])
    update_map()

# Dibujar mapa en el lienzo
def update_map():
    canvas.delete("all")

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
                    canvas.create_line(x1, y1, x2, y2, fill="white", width=3)
                else:
                    canvas.create_line(x1, y1, x2, y2, fill="black", width=3)
            else:
                canvas.create_line(x1, y1, x2, y2, fill=color, width=3)

        # Dibujar estaciones
        for station in estaciones:
            x, y = scale_coordinates(station["x"], station["y"])
            fill_color = color if station["nombre"] not in distancia.transbordos else "#FFFFFF"
            outline_color = "#000000" if station["nombre"] in distancia.transbordos else color

            # Resaltar estaciones si están en la ruta óptima
            if station["nombre"] in route_stations:
                fill_color = "black"
                outline_color = "black"

            canvas.create_oval(x - 5, y - 5, x + 5, y + 5, fill=fill_color, outline=outline_color)

            # Dibujar nombres usando las coordenadas de xNom y yNom
            x_nom = station["xNom"]
            y_nom = station["yNom"]
            x_text, y_text = scale_coordinates(x_nom, y_nom)  # Escalar coordenadas para la posición del nombre
            canvas.create_text(x_text, y_text + 10, text=station["nombre"], fill=current_mode["text"], anchor="n", font=("Helvetica", 8))

    # Dibujar líneas de transbordo en color gris
    for transbordo in distancia.transbordos:
        origen = transbordo["origen"]
        destino = transbordo["destino"]

        origen_station = None
        destino_station = None

        # Buscar las estaciones de origen y destino
        for line in lines:
            for station in line["estaciones"]:
                if station["nombre"] == origen:
                    origen_station = station
                elif station["nombre"] == destino:
                    destino_station = station

        if origen_station and destino_station:
            x1, y1 = scale_coordinates(origen_station["x"], origen_station["y"])
            x2, y2 = scale_coordinates(destino_station["x"], destino_station["y"])
            canvas.create_line(x1, y1, x2, y2, fill="gray", width=2)  # Línea de transbordo gris

    # Dibujar estaciones seleccionadas
    if origin_station:
        x, y = scale_coordinates(origin_station["x"], origin_station["y"])
        canvas.create_oval(x - 5, y - 5, x + 5, y + 5, fill="#6df005")
    if destination_station:
        x, y = scale_coordinates(destination_station["x"], destination_station["y"])
        canvas.create_oval(x - 5, y - 5, x + 5, y + 5, fill="orange")

# Manejar clics en el lienzo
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
            origin_combo.set(origin_station["nombre"])  # Actualizar combobox
        elif destination_station is None:
            destination_station = clicked_station
            destination_combo.set(destination_station["nombre"])  # Actualizar combobox
        else:
            origin_station = clicked_station
            destination_station = None
            origin_combo.set(origin_station["nombre"])  # Actualizar combobox
            destination_combo.set("")  # Limpiar combobox

        update_info_text()
        update_map()

# Seleccionar estación desde combobox
def on_origin_select(event):
    global origin_station
    selected_station = origin_combo.get()
    for station in all_stations:
        if station["nombre"] == selected_station:
            origin_station = station
            update_info_text()
            update_map()
            break

def on_destination_select(event):
    global destination_station
    selected_station = destination_combo.get()
    for station in all_stations:
        if station["nombre"] == selected_station:
            destination_station = station
            update_info_text()
            update_map()
            break

# Crear ventana principal
root = tk.Tk()
root.title("Metro de Buenos Aires")
root.geometry(f"{MAP_WIDTH + 300}x{MAP_HEIGHT}+{root.winfo_screenwidth()//2 - (MAP_WIDTH + 300)//2}+{root.winfo_screenheight()//2 - MAP_HEIGHT//2}")

# Crear un Notebook para las pestañas
notebook = ttk.Notebook(root)
notebook.pack(fill=tk.BOTH, expand=True)

# Pestaña del mapa
map_frame = tk.Frame(notebook)
notebook.add(map_frame, text="Mapa")

# Crear marco para la parte izquierda (botones e información)
left_frame = tk.Frame(map_frame, width=300, bg="#9A9A9A")
left_frame.pack(side=tk.LEFT, fill=tk.Y)

# Botones
calc_button = tk.Button(left_frame, text="Calcular ruta", command=calcular_tiempo)
calc_button.pack(pady=10, padx=50, fill=tk.X)

mode_button = tk.Button(left_frame, text="Modo Día/Noche", command=toggle_mode)
mode_button.pack(pady=10, padx=50, fill=tk.X)

# Combobox para seleccionar origen y destino
origin_combo = ttk.Combobox(left_frame, values=[station["nombre"] for station in all_stations], state="readonly")
origin_combo.bind("<<ComboboxSelected>>", on_origin_select)
origin_combo.set("Seleccionar origen")
origin_combo.pack(pady=10, padx=10)

destination_combo = ttk.Combobox(left_frame, values=[station["nombre"] for station in all_stations], state="readonly")
destination_combo.bind("<<ComboboxSelected>>", on_destination_select)
destination_combo.set("Seleccionar destino")
destination_combo.pack(pady=10, padx=10)

# Etiqueta de información
info_label = tk.Label(left_frame, text="", bg="#FFFFFF", anchor="nw", justify=tk.LEFT, wraplength=250)
info_label.pack(pady=8, padx=8, fill=tk.BOTH, expand=True)

# Lienzo para el mapa
canvas = Canvas(map_frame, bg=current_mode["background"], width=MAP_WIDTH, height=MAP_HEIGHT)
canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
canvas.bind("<Button-1>", on_canvas_click)

# Pestaña de instrucciones
instructions_frame = tk.Frame(notebook)
notebook.add(instructions_frame, text="Instrucciones")

# Crear la etiqueta con las instrucciones
instructions_text = """INSTRUCCIONES DE USO

1. Seleccione  la estación de origen, haciendo click izquierdo sobre ella o seleccionándola en el desplegable.
2. Seleccione la estación de destino de la misma forma que la de origen.
3. Pulse el botón de 'Calcular ruta' para obtener la ruta más corta entre las estaciones seleccionadas previamente.

También puede seleccionar el modo claro/oscuro, con el que más cómodo se sienta."""

instructions_label = tk.Label(instructions_frame, text=instructions_text, bg="#FFFFFF", anchor="nw", justify=tk.LEFT, font=("Helvetica", 12))
instructions_label.pack(padx=20, pady=20)

root.mainloop()
