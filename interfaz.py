import tkinter as tk
from tkinter import Canvas, ttk, PhotoImage
import json
import distancia
from PIL import Image, ImageTk, ImageDraw  # Importar Pillow

# Configuración inicial
LIGHT_MODE = {
    "background": "#FFFFFF",
    "text": "#000000",
    "line_colors": {
        "A": "#07d5f2",  # Cian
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

# Ajustar el mapa a la ventana
MAP_WIDTH = 900
MAP_HEIGHT = 700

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

# Función para resetear la ruta
def reset_route():
    global origin_station, destination_station, time_text, optimal_route_text, route_stations

    # Resetear variables
    origin_station = None
    destination_station = None
    time_text = ""
    optimal_route_text = ""
    route_stations = []

    # Resetear interfaz
    origin_combo.set("Seleccionar origen")
    destination_combo.set("Seleccionar destino")
    update_info_text()  # Actualizar la etiqueta de información
    update_map()  # Redibujar el mapa sin ruta óptima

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


def draw_transfers():
    #"""Dibuja los transbordos como líneas resalta las estaciones de transbordo"""
    for transfer in distancia.transbordos:  # Asumiendo que distancia.transbordos contiene las estaciones de transbordo
        # Encontrar las estaciones involucradas en el transbordo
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

            # Dibujar la línea discontinua para el transbordo
            if current_mode["background"] == "#1E1E1E":
                canvas.create_line(x1, y1, x2,y2, fill="WHITE", width=4)
            else:
                canvas.create_line(x1, y1, x2, y2, fill="BLACK", width=4)


            # Resaltar las estaciones de transbordo
            if origen["nombre"] in route_stations:
                canvas.create_oval(x1 - 8, y1 - 8, x1 + 8, y1 + 8, fill="white", outline="black")
            if destino["nombre"] in route_stations:
                canvas.create_oval(x2 - 8, y2 - 8, x2 + 8, y2 + 8, fill="white", outline="black")

# Dibujar mapa en el lienzo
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
                    canvas.create_line(x1, y1, x2, y2, fill="white", width=5)
                else:
                    canvas.create_line(x1, y1, x2, y2, fill="orange", width=5)
            else:
                canvas.create_line(x1, y1, x2, y2, fill=color, width=4)

        # Dibujar estaciones
        for station in estaciones:
            x, y = scale_coordinates(station["x"], station["y"])
            fill_color = color if station["nombre"] not in distancia.transbordos else "#FFFFFF"
            outline_color = "#000000" if station["nombre"] in distancia.transbordos else color

            canvas.create_oval(x - 5, y - 5, x + 5, y + 5, fill=fill_color, outline=outline_color)

            # Dibujar nombres usando las coordenadas de xNom y yNom
            x_nom = station["xNom"]
            y_nom = station["yNom"]
            x_text, y_text = scale_coordinates(x_nom, y_nom)  # Escalar coordenadas para la posición del nombre
            canvas.create_text(x_text, y_text + 10, text=station["nombre"], fill = fill_color, anchor="n", font=("Helvetica", 8))

    # Dibujar estaciones seleccionadas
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
# Activar pantalla completa
root.attributes("-fullscreen", True)

# Función para salir de pantalla completa
def exit_fullscreen(event=None):
    root.attributes("-fullscreen", False)

# Asignar la tecla Escape para salir de pantalla completa
root.bind("<Escape>", exit_fullscreen)

# Crear un Notebook para las pestañas
notebook = ttk.Notebook(root)
notebook.pack(fill=tk.BOTH, expand=True)

# Pestaña del mapa
map_frame = tk.Frame(notebook)
notebook.add(map_frame, text="Mapa")

# Crear marco para la parte izquierda (botones e información)
left_frame = tk.Frame(map_frame, width=300, bg="#001755")
left_frame.pack(side=tk.LEFT, fill=tk.Y)
left_frame.pack_propagate(False)

# Crear un marco para el título y el mapa
title_frame = tk.Frame(map_frame, bg="#FFFFFF")
title_frame.pack(side=tk.TOP, fill=tk.X)

# Título en la parte superior de la pestaña "Mapa"
title_label = tk.Label(map_frame, text="METRO DE BUENOS AIRES", bg="#FFFFFF", fg="#001755", font=("Helvetica", 16, "bold"), anchor="w")
title_label.pack(side=tk.TOP, padx=10, pady=10)

# Botones
calc_button = tk.Button(left_frame, text="Calcular ruta", command=calcular_tiempo)
calc_button.pack(pady=10, padx=50, fill=tk.X)

reset_button = tk.Button(left_frame, text="Resetear", command=reset_route)  # Botón de reset
reset_button.pack(pady=10, padx=50, fill=tk.X)

# # Botón de modo día/noche (ahora al fondo)
mode_button = tk.Button(left_frame, text="Modo Día/Noche", command=toggle_mode, borderwidth=0)
mode_button.pack(pady=10, padx=50, side=tk.BOTTOM, fill=tk.X)

# Combobox para seleccionar origen y destino
origin_combo = ttk.Combobox(left_frame, values=sorted([station["nombre"] for station in all_stations]), state="readonly")
origin_combo.bind("<<ComboboxSelected>>", on_origin_select)
origin_combo.set("Seleccionar origen")
origin_combo.pack(pady=10, padx=50, fill=tk.X)

destination_combo = ttk.Combobox(left_frame, values=sorted([station["nombre"] for station in all_stations]), state="readonly")
destination_combo.bind("<<ComboboxSelected>>", on_destination_select)
destination_combo.set("Seleccionar destino")
destination_combo.pack(pady=10, padx=50, fill=tk.X)

# Etiqueta de información
info_label = tk.Label(left_frame, text="", bg="#FFFFFF", anchor="nw", justify=tk.LEFT, wraplength=250)
info_label.pack(pady=8, padx=8, fill=tk.BOTH, expand=True)

# Lienzo para el mapa
canvas = Canvas(map_frame, bg=current_mode["background"], width=MAP_WIDTH, height=MAP_HEIGHT)
canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
canvas.bind("<Button-1>", on_canvas_click)


# Función para crear una imagen con contorno redondeado
# def make_rounded_image(image_path, size):
#     img = Image.open(image_path).convert("RGBA")  # Abrir la imagen y convertir a RGBA
#     img = img.resize((size, size), Image.BICUBIC)  # Redimensionar la imagen

#     mask = Image.new("L", (size, size), 0)  # Crear una máscara circular
#     draw = ImageDraw.Draw(mask)
#     draw.ellipse((0, 0, size, size), fill=255)  # Dibujar un círculo en la máscara
#     rounded_img = Image.new("RGBA", (size, size), (0, 0, 0, 0))  # Imagen transparente
#     rounded_img.paste(img, (0, 0), mask=mask)  # Aplicar la máscara
#     return rounded_img

# # Cargar y preparar la imagen redondeada
# rounded_logo = make_rounded_image("codigo/.venv/subte.jpg", 100)  # Cambia 100 al tamaño deseado
# logo_tk = ImageTk.PhotoImage(rounded_logo)

# Dibujar el logo en el Canvas (dentro del mapa)
# def draw_logo():
#     x, y = 50, 50  # Posición dentro del mapa
#     canvas.create_image(x, y, image=logo_tk, anchor="nw")
#     # Contorno (opcional)
#     canvas.create_oval(x, y, x + 100, y + 100, outline="blue", width=2)


###PESTAÑA INSTRUCCIONES
# Pestaña de instrucciones
instructions_frame = tk.Frame(notebook)
notebook.add(instructions_frame, text="Instrucciones")

# Título en la parte superior de la pestaña "instrucciones"
title_label = tk.Label(instructions_frame, text="INSTRUCCIONES", bg="#FFFFFF", fg="#001755", font=("Helvetica", 16, "bold"), anchor="w")
title_label.pack(side=tk.TOP, padx=10, pady=10)

# Crear la etiqueta con las instrucciones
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
# Pestaña de instrucciones
creditos_frame = tk.Frame(notebook)
notebook.add(creditos_frame, text="Créditos")

# Título en la parte superior de la pestaña "instrucciones"
title_label = tk.Label(creditos_frame, text="CRÉDITOS", bg="#FFFFFF", fg="#001755", font=("Helvetica", 16, "bold"), anchor="w")
title_label.pack(side=tk.TOP, padx=10, pady=10)


# Crear la etiqueta con las instrucciones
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

logo1 = Image.open("etsiinf.png")
logo1 = logo1.resize((100, 100))  # Ajusta el tamaño según sea necesario
logo1_tk = ImageTk.PhotoImage(logo1)

# logo2 = Image.open("codigo\.venv\upm.png")
# logo2 = logo2.resize((100, 100))  # Ajusta el tamaño según sea necesario
# logo2_tk = ImageTk.PhotoImage(logo2)

logo3 = Image.open("subte.jpg")
logo3 = logo3.resize((100, 100))  # Ajusta el tamaño según sea necesario
logo3_tk = ImageTk.PhotoImage(logo3)

logo1_label = tk.Label(creditos_frame, image=logo1_tk, bg="#B0E0E6")
logo1_label.image = logo1_tk
logo1_label.pack(side=tk.TOP, padx=10)

# logo2_label = tk.Label(creditos_frame, image=logo2_tk, bg="#B0E0E6")
# logo2_label.image = logo2_tk
# logo2_label.pack(side=tk.RIGHT, padx=10)

logo3_label = tk.Label(map_frame, image=logo3_tk, bg="#B0E0E6")
logo3_label.image = logo3_tk
logo3_label.pack(side=tk.BOTTOM, padx=50, pady=50)


# Ejecutar la actualización del mapa
update_map()
# draw_logo()  # Añadir el logo en el mapa
root.mainloop()