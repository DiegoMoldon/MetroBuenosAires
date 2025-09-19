import pygame, os
import json
import distancia

os.environ['SDL_VIDEO_CENTERED'] = '1'

# Colores
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
BLUE = (0, 60, 188)
# Colores para los modos claro y oscuro
LIGHT_MODE = {
    "background": (255, 255, 255),"text": (0, 0, 0),"line_colors": {
        "A": (0, 255, 255),  # Cian
        "B": (255, 0, 0),  # Rojo
        "C": (0, 0, 255),  # Azul oscuro
        "D": (0, 140, 0),  # Verde
        "E": (122, 0, 201),  # Morado
    },
}
DARK_MODE = {"background": (30, 30, 30),"text": (200, 200, 200),"line_colors": {
        "A": (85, 233, 248), "B": (255, 100, 100),"C": (67, 149, 255), "D": (71, 214, 75),"E": (199, 112, 255),},}

# Variables para estaciones seleccionadas
origin_station = None
destination_station = None
time_text = ""
optimal_route_text = ""

# Configuración inicial del modo actual
current_mode = LIGHT_MODE
# Configuración del botón
button_width = 60
button_height = 30
button_position = (20, 630)
button_circle_radius = button_height // 1.5
button_circle_x = button_position[0] + button_circle_radius / 1.3
button_circle_y = button_position[1] + button_height // 2
button_offset = button_width - button_height  # Espacio para mover el círculo
circle_position_x = button_circle_x
is_dark_mode = False  # Estado inicial del modo

# Cargar la imagen luna y sol
luna = pygame.image.load("luna.png")
sol = pygame.image.load("sol.png")

# Escalar la imagen si es necesario para adaptarla a la pantalla
luna = pygame.transform.scale(luna, (26, 26)) 
sol = pygame.transform.scale(sol, (26, 26)) 


# Configuración inicial de Pygame
pygame.init()
pygame.font.init()
screen = pygame.display.set_mode((900, 700), pygame.RESIZABLE)
info = pygame.display.Info()
SCREEN_WIDTH, SCREEN_HEIGHT = info.current_w, info.current_h
pygame.display.set_caption("METRO BUENOS AIRES")
clock = pygame.time.Clock()
station_font = pygame.font.SysFont('Helvetica', 16 * (int)(SCREEN_WIDTH / 700))  # Fuente más legible y tamaño ajustado

# Crear un conjunto de estaciones con transbordos
estaciones_transbordos = set()
for transbordo in distancia.transbordos:  # Usamos la lista importada de distancia.py transbordos
    estaciones_transbordos.add(transbordo["origen"])
    estaciones_transbordos.add(transbordo["destino"])

# Cargar líneas y estaciones
def load_lines(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        lines = json.load(file)
    return lines["lineas"]
lines = load_lines("estaciones.json")

# Función para rotar el texto completo
def rotar_texto(text_surface, angle):
    return pygame.transform.rotate(text_surface, angle)

def dividir_texto_en_lineas(texto, fuente, max_ancho):
    
    # Divide el texto en líneas según el ancho máximo permitido.
    # :param texto: El texto a dividir.
    # :param fuente: Fuente de Pygame para medir el texto.
    # :param max_ancho: El ancho máximo en píxeles.
    # :return: Una lista de líneas ajustadas al ancho.
    
    palabras = texto.split(" ")
    lineas = []
    linea_actual = ""

    for palabra in palabras:
        if fuente.size(linea_actual + palabra + " ")[0] <= max_ancho:
            linea_actual += palabra + " "
        else:
            lineas.append(linea_actual.strip())
            linea_actual = palabra + " "
    if linea_actual:
        lineas.append(linea_actual.strip())

    return lineas

def obtener_coordenadas(nombre):
    for line in lines:
        for station in line["estaciones"]:
            if station["nombre"] == nombre:
                return station["x"] * 700 / 900, station["y"] * 700 / 900
    return None  # Si no se encuentra la estación

def rotar_texto(text_surface, angle):
    return pygame.transform.rotate(text_surface,angle)


# Función para detectar clic en las estaciones
def get_station_at_pos(pos, lines):
    for line in lines:
        for station in line["estaciones"]:
            x, y = station["x"] * SCREEN_WIDTH / 900, station["y"] * SCREEN_HEIGHT / 900
            if (x - pos[0]) ** 2 + (y - pos[1]) ** 2 <= 100 * SCREEN_HEIGHT / 900:
                return station
    return None

# Función para calcular el tiempo
def calcular_tiempo():
    global time_text, optimal_route_text
    if origin_station and destination_station:
        time_list = distancia.set_estaciones(origin_station['nombre'], destination_station['nombre'])
        recorrido = " -> ".join(time_list[:-1])  # Nodos del recorrido
        time_text = f"Tiempo estimado: {int(time_list[-1])} minutos y {int((time_list[-1] - int(time_list[-1])) * 60)} segundos"
        optimal_route_text  = f"Recorrido: {recorrido}"
        #print(f"Tiempo estimado calculado: {time_list[-1]} minutos y {int((time_list[-1] - int(time_list[-1])) * 60)} segundos")

# Dibujar las estaciones y líneas
def load_map():

    global SCREEN_WIDTH, SCREEN_HEIGHT, button_rect
    info = pygame.display.Info()
    SCREEN_WIDTH, SCREEN_HEIGHT = info.current_w, info.current_h

    info_font = pygame.font.Font(None, int(23 * SCREEN_WIDTH / 700))
    button_font = pygame.font.Font(None, int(25 * SCREEN_WIDTH / 700))
    
    # Actualizar el tamaño y posición del botón
    button_width = int(175 * SCREEN_WIDTH / 900)
    button_height = int(50 * SCREEN_HEIGHT / 700)
    button_x = int(10 * SCREEN_WIDTH / 900)
    button_y = int(400 * SCREEN_HEIGHT / 700)
    button_rect = pygame.Rect(button_x, button_y, button_width, button_height)
    

    ###########INTENTAR QUE LOS TRANSBORDOS AL AGRANDAR/EMPEQUEÑECER LA PANTALLA NO SE MUEVAN########
#     # Calcular el factor de escala basado en las dimensiones actuales de la pantalla
#     scale_factor_x = SCREEN_WIDTH / 900  # Factor de escala para el ancho
#     scale_factor_y = SCREEN_HEIGHT / 900  # Factor de escala para el alto

# # Ajustar el grosor de las líneas proporcionalmente
#     line_outer_thickness = int(8 * scale_factor_x)  # Grosor externo
#     line_inner_thickness = int(4 * scale_factor_x)  # Grosor interno

    #dibujar lineas entre transbordos
    for transbordo in distancia.transbordos:
        origen = transbordo["origen"]
        destino = transbordo["destino"]
        pos_origen = obtener_coordenadas(origen)
        pos_destino = obtener_coordenadas(destino)
        if pos_origen and pos_destino:
            x1, y1 = pos_origen
            x2, y2 = pos_destino
            # pygame.draw.line(screen, (0,0,0), (x1, y1), (x2, y2), line_outer_thickness)  # Línea blanca (trazo)(trazo)
            # pygame.draw.line(screen, (255,255,255), (x1, y1), (x2, y2), line_inner_thickness)  # Línea blanca (trazo)(trazo)

            pygame.draw.line(screen, (0,0,0), (x1 * SCREEN_WIDTH / 700, y1 * SCREEN_HEIGHT / 700), (x2 * SCREEN_WIDTH / 700, y2 * SCREEN_HEIGHT / 700), 8)  # Línea blanca (trazo)(trazo)
            pygame.draw.line(screen, (255,255,255), (x1 * SCREEN_WIDTH / 700, y1 * SCREEN_HEIGHT / 700), (x2 * SCREEN_WIDTH / 700, y2 * SCREEN_HEIGHT / 700), 4)  # Línea blanca (trazo)(trazo)

    for line in lines:
        color = current_mode["line_colors"].get(line["linea"], BLACK) #DARK_MODE=current_mode["line_colors"]
        estaciones = line["estaciones"]

        for i in range(len(estaciones) - 1):
            x1, y1 = estaciones[i]["x"] * SCREEN_WIDTH / 900, estaciones[i]["y"] * SCREEN_HEIGHT / 900
            x2, y2 = estaciones[i + 1]["x"] * SCREEN_WIDTH / 900, estaciones[i + 1]["y"] * SCREEN_HEIGHT / 900
            pygame.draw.line(screen, color, (x1, y1), (x2, y2), 5)

        for station in estaciones:
            x, y = station["x"] * SCREEN_WIDTH / 900, station["y"] * SCREEN_HEIGHT / 900
            #pygame.draw.circle(screen, color, (int(x), int(y)), int(10 * SCREEN_WIDTH / 900))
            if station["nombre"] in estaciones_transbordos:
                circle_color = (255, 255, 255)  # Blanco
                circle_border_color = (0,0,0)  # Color de la línea
            else:
                circle_color = color  # Color de la línea para estaciones normales
                circle_border_color = color  # Igual borde  
            pygame.draw.circle(screen, circle_border_color, (x, y), 8)  # Borde del círculo
            pygame.draw.circle(screen, circle_color, (x, y), 6)  # Círculo interno  
            

            # Verificar si 'xNom' y 'yNom' existen en la estación
            if "xNom" in station and "yNom" in station:
                posicion_x_nom = station["xNom"] * SCREEN_WIDTH / 900
                posicion_y_nom = station["yNom"] * SCREEN_HEIGHT / 900
            else:
                # Usar posición por defecto si no existen en el JSON
                posicion_x_nom = x + 15
                posicion_y_nom = y + 15
            
            # Dibujar el nombre de la estación usando las posiciones ajustadas del JSON
            text_surface = station_font.render(station["nombre"], True, color)
            if station["nombre"] == "BOLIVAR" or station["nombre"] == "BELGRANO" or station["nombre"] == "INDEPENDENCIA (E)" or station["nombre"] == "INDEPENDENCIA (C)" \
                or station["nombre"] == "SAN JUAN" or station["nombre"] == "CONSTITUCION" or station["nombre"] == "DIAGONAL NORTE" or station["nombre"] == "CATEDRAL" \
                    or station["nombre"] == "RETIRO" or station["nombre"] == "SAN MARTIN" or station["nombre"] == "PLAZA DE MAYO":
                text_surface_rotated = rotar_texto(text_surface, 0)
            else:
                text_surface_rotated = rotar_texto(text_surface, 45)  # Rotar el texto completo 45 grados

            screen.blit(text_surface_rotated, (posicion_x_nom, posicion_y_nom))

            if station == origin_station:
                pygame.draw.circle(screen, (0, 255, 0), (int(x), int(y)), int(10 * SCREEN_WIDTH / 900))
            elif station == destination_station:
                pygame.draw.circle(screen, (255, 165, 0), (int(x), int(y)), int(10 * SCREEN_WIDTH / 900))
            
            
    
    #TEXTO QUE SE MUESTRA EN LA PANTALLA (ORIGEN, DESTINO, TIEMPO)
    if origin_station:                      
        origin_text = info_font.render("Origen: " + f" {origin_station['nombre']}", False, (0, 255, 0))
    else:
        if current_mode == LIGHT_MODE:
            origin_text = info_font.render("Origen: ", False, (0, 0, 0))
        else:
            origin_text = info_font.render("Origen: ", False, (255, 255, 255))
    screen.blit(origin_text, (int(10 * SCREEN_WIDTH / 700), int(10 * SCREEN_HEIGHT / 700))) #ORIGEN
    if destination_station:
        dest_text = info_font.render(f"Destino: {destination_station['nombre']}", False, (255, 165, 0))
    else:
        if current_mode == LIGHT_MODE:
            dest_text = info_font.render("Destino: ", False, (0, 0, 0))
        else:
            dest_text = info_font.render("Destino: ", False, (255, 255, 255))
    screen.blit(dest_text, (int(10 * SCREEN_WIDTH / 700), int(40 * SCREEN_HEIGHT / 700))) #DESTINO
    if time_text:                                                                           
        time_display = info_font.render(time_text, False, current_mode["text"])
        screen.blit(time_display, (int(10 * SCREEN_WIDTH / 700), int(70 * SCREEN_HEIGHT / 700))) #muestra solo al principio, al hacer 1 click desaparece
        if optimal_route_text:  # Si hay texto de ruta óptima
            max_width = int(SCREEN_WIDTH * 0.23)  # Ancho máximo del texto (80% del ancho de la pantalla)
            line_spacing = 5  # Espaciado entre líneas
            y_offset = int(100 * SCREEN_HEIGHT / 700)  # Punto inicial en el eje Y
    
            # Divide el texto en líneas según el ancho máximo
            lineas = dividir_texto_en_lineas(optimal_route_text, info_font, max_width)
    
            # Renderiza y dibuja cada línea
            for i, linea in enumerate(lineas):
                ruta_display = info_font.render(linea, False, current_mode["text"])
                screen.blit(ruta_display, (int(10 * SCREEN_WIDTH / 700), y_offset + i * (info_font.get_height() + line_spacing)))
    
    # Dibujar el botón
    button_color = GRAY if origin_station and destination_station else WHITE
    pygame.draw.rect(screen, button_color, button_rect, border_radius=10) #Cuando se seleccionan las dos estaciones se pone en gris.
    #pygame.draw.rect(screen, BLACK, button_rect, 2)
    pygame.draw.rect(screen, BLUE, button_rect, width=3, border_radius=10)  # Borde
    button_text = button_font.render("Calcular ruta", True, BLACK)
    text_rect = button_text.get_rect(center=button_rect.center)
    screen.blit(button_text, text_rect)

#Modo Noche/Dia
def draw_mode_button():
    global circle_position_x
    button_color = (223, 222, 222) if not is_dark_mode else (255, 255, 255)
    pygame.draw.rect(screen, button_color, (*button_position, button_width, button_height), border_radius=25)

    circle_color = (255, 255, 255) if not is_dark_mode else (42, 42, 44)
    pygame.draw.circle(screen, circle_color, (circle_position_x, button_circle_y), button_circle_radius - 5)

# Alternar entre modos
def toggle_mode():
    global is_dark_mode, current_mode, circle_position_x
    is_dark_mode = not is_dark_mode
    current_mode = DARK_MODE if is_dark_mode else LIGHT_MODE
    circle_position_x = button_circle_x + (button_offset if is_dark_mode else 0)
     
# Bucle principal del programa
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.VIDEORESIZE:
            # Actualizar el tamaño de la pantalla cuando se redimensiona
            screen = pygame.display.set_mode((event.w, event.h), pygame.RESIZABLE)
            SCREEN_WIDTH, SCREEN_HEIGHT = event.w, event.h
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Clic izquierdo
                if button_rect.collidepoint(event.pos) and origin_station and destination_station:
                    calcular_tiempo()
                else:
                    clicked_station = get_station_at_pos(event.pos, lines)
                    if clicked_station:
                        if origin_station is None:
                            origin_station = clicked_station
                        elif destination_station is None:
                            destination_station = clicked_station
                        else:
                            origin_station = clicked_station
                            destination_station = None
                        time_text = ""
            if button_position[0] <= event.pos[0] <= button_position[0] + button_width and \
                button_position[1] <= event.pos[1] <= button_position[1] + button_height:
                toggle_mode()

    screen.fill(current_mode["background"])
    load_map()
    draw_mode_button()

    # Dibujar la imagen en la pantalla
    screen.blit(luna, (50, 631))
    screen.blit(sol, (22, 631))

    pygame.display.flip()
    clock.tick(30)

pygame.quit()
