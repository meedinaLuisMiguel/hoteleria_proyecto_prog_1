"""Sistema de reservas del Gran Hotel para terminal e interfaz gráfica."""

import sys
import tkinter as tk
from contextlib import redirect_stdout
from io import StringIO
from tkinter import messagebox, ttk

#
HABITACIONES = {}
VENTANA = None
TARJETAS_HABITACION = {}
RESUMEN_GUI = {}


def inicializar_habitaciones():
    """Crea las ocho habitaciones libres con sus tarifas correspondientes.

    Retorna:
        dict: Habitaciones numeradas del 1 al 8 y sus datos iniciales.
    """
    habitaciones = {}
    for numero in range(1, 9):
        tarifa = 90000 if numero <= 4 else 140000
        habitaciones[numero] = {
            "estado": "LIBRE",
            "nombre": "",
            "noches": 0,
            "cargo_adicional": 0.0,
            "total": 0.0,
            "tarifa": tarifa,
        }
    return habitaciones


def validar_numero(texto):
    """Convierte texto a entero o retorna None si no es válido.

    Parámetros:
        texto (str): Valor que se desea convertir.

    Retorna:
        int | None: Entero convertido o None.
    """
    try:
        return int(str(texto).strip())
    except (TypeError, ValueError):
        return None


def validar_decimal(texto):
    """Convierte texto a decimal no negativo o retorna None.

    Parámetros:
        texto (str): Valor que se desea convertir.

    Retorna:
        float | None: Decimal convertido o None.
    """
    try:
        valor = float(str(texto).strip().replace(",", "."))
        if valor < 0:
            return None
        return valor
    except (TypeError, ValueError):
        return None


def calcular_total_reserva(tarifa, noches, cargo_adicional):
    """Calcula el total y aplica 10 % de descuento al alojamiento desde 5 noches.

    Parámetros:
        tarifa (float): Precio por noche.
        noches (int): Cantidad de noches.
        cargo_adicional (float): Cargo adicional por noche.

    Retorna:
        float: Total de la reserva.
    """
    alojamiento = tarifa * noches
    cargos_totales = cargo_adicional * noches
    if noches >= 5:
        alojamiento *= 0.90
    return alojamiento + cargos_totales


def registrar_reserva(num_hab, nombre, noches, cargo_adicional):
    """Registra una reserva válida e informa el resultado en la terminal.

    Parámetros:
        num_hab (int): Número de habitación entre 1 y 8.
        nombre (str): Nombre del huésped.
        noches (int): Cantidad de noches mayor que cero.
        cargo_adicional (float): Cargo no negativo por noche.

    Retorna:
        bool: True si se registró la reserva; False si fue rechazada.
    """
    if num_hab not in HABITACIONES:
        print("Error: la habitación debe estar entre 1 y 8.")
        return False
    if HABITACIONES[num_hab]["estado"] == "OCUPADA":
        print("Error: la habitación %d ya está ocupada." % num_hab)
        return False
    if noches <= 0:
        print("Error: la cantidad de noches debe ser mayor que cero.")
        return False
    if cargo_adicional < 0:
        print("Error: el cargo adicional no puede ser negativo.")
        return False

    nombre = str(nombre).strip()
    if not nombre:
        print("Error: el nombre del huésped no puede estar vacío.")
        return False

    datos = HABITACIONES[num_hab]
    datos["estado"] = "OCUPADA"
    datos["nombre"] = nombre
    datos["noches"] = noches
    datos["cargo_adicional"] = cargo_adicional
    datos["total"] = calcular_total_reserva(
        datos["tarifa"], noches, cargo_adicional
    )
    print(
        "Reserva registrada: habitación %d a nombre de %s. Total: $%.2f"
        % (num_hab, nombre, datos["total"])
    )
    return True


def buscar_por_habitacion(num_hab):
    """Muestra en la terminal los datos de una habitación.

    Parámetros:
        num_hab (int): Número de habitación que se desea consultar.

    Retorna:
        dict | None: Datos de la habitación o None si no existe.
    """
    if num_hab not in HABITACIONES:
        print("Error: la habitación debe estar entre 1 y 8.")
        return None

    datos = HABITACIONES[num_hab]
    print("\nHabitación %d" % num_hab)
    print("Estado: %s" % datos["estado"])
    print("Tarifa: $%d por noche" % datos["tarifa"])
    if datos["estado"] == "OCUPADA":
        print("Huésped: %s" % datos["nombre"])
        print("Noches: %d" % datos["noches"])
        print("Cargo adicional por noche: $%.2f" % datos["cargo_adicional"])
        print("Total vigente: $%.2f" % datos["total"])
    return datos


def modificar_huesped(num_hab, nuevo_nombre):
    """Cambia el nombre del huésped de una reserva activa.

    Parámetros:
        num_hab (int): Número de habitación.
        nuevo_nombre (str): Nombre nuevo del huésped.

    Retorna:
        bool: True si se modificó; False si no fue posible.
    """
    if num_hab not in HABITACIONES:
        print("Error: la habitación debe estar entre 1 y 8.")
        return False
    if HABITACIONES[num_hab]["estado"] == "LIBRE":
        print("Error: no hay una reserva activa en esa habitación.")
        return False

    nuevo_nombre = str(nuevo_nombre).strip()
    if not nuevo_nombre:
        print("Error: el nombre del huésped no puede estar vacío.")
        return False

    datos = HABITACIONES[num_hab]
    nombre_anterior = datos["nombre"]
    datos["nombre"] = nuevo_nombre
    print("Huésped actualizado: %s -> %s" % (nombre_anterior, nuevo_nombre))
    return True


def cancelar_reserva(num_hab):
    """Muestra el estado antes y después de cancelar una reserva activa.

    Parámetros:
        num_hab (int): Número de habitación que se desea liberar.

    Retorna:
        bool: True si se canceló; False si no existía una reserva.
    """
    if num_hab not in HABITACIONES:
        print("Error: la habitación debe estar entre 1 y 8.")
        return False

    datos = HABITACIONES[num_hab]
    if datos["estado"] == "LIBRE":
        print("Error: la habitación %d no tiene una reserva activa." % num_hab)
        return False

    estado_antes = (
        "Habitación %d - OCUPADA\n"
        "Huésped: %s\n"
        "Noches: %d\n"
        "Cargo adicional por noche: $%.2f\n"
        "Total: $%.2f"
        % (
            num_hab,
            datos["nombre"],
            datos["noches"],
            datos["cargo_adicional"],
            datos["total"],
        )
    )

    datos["estado"] = "LIBRE"
    datos["nombre"] = ""
    datos["noches"] = 0
    datos["cargo_adicional"] = 0.0
    datos["total"] = 0.0

    estado_despues = "Habitación %d - LIBRE\nSin reserva activa" % num_hab
    print(
        "ESTADO ANTES DE CANCELAR:\n%s\n\n"
        "RESERVA CANCELADA\n\n"
        "ESTADO DESPUÉS DE CANCELAR:\n%s"
        % (estado_antes, estado_despues)
    )
    return True


def calcular_resumen():
    """Cuenta habitaciones libres y ocupadas, y suma los totales vigentes.

    Retorna:
        tuple: Cantidad de reservas activas, libres y total vigente.
    """
    activas = 0
    libres = 0
    total = 0.0
    for datos in HABITACIONES.values():
        if datos["estado"] == "OCUPADA":
            activas += 1
            total += datos["total"]
        else:
            libres += 1

    print("\nRESUMEN")
    print("=== Reservas activas: %d ===" % activas)
    print("=== Habitaciones libres: %d ===" % libres)
    print("=== Total vigente: $%.2f ===" % total)
    return activas, libres, total


def consultar_disponibilidad():
    """Imprime el estado, huésped y tarifa de cada habitación.

    Retorna:
        None
    """
    print("\n=== DISPONIBILIDAD ===")
    print("-" * 67)
    print("=== %-12s %-12s %-22s %s ===" % ("Habitación", "Estado", "Huésped", "Tarifa/noche"))
    print("-" * 67)
    for numero, datos in HABITACIONES.items():
        nombre = datos["nombre"] if datos["nombre"] else "-"
        print(
            "=== %-12d %-12s %-22s $%d ==="
            % (numero, datos["estado"], nombre[:22], datos["tarifa"])
        )
    print("-" * 67)


def presentar_resumen_general():
    """Presenta reservas activas, habitaciones libres y el total vigente.

    Retorna:
        None
    """
    activas = []
    libres = []
    total = 0.0
    for numero, datos in HABITACIONES.items():
        if datos["estado"] == "OCUPADA":
            activas.append(
                "Habitación %d | %s | %d noches | $%.2f"
                % (numero, datos["nombre"], datos["noches"], datos["total"])
            )
            total += datos["total"]
        else:
            libres.append(str(numero))

    print("\n=== RESUMEN GENERAL ===")
    print("\n=== Reservas activas: ===")
    print("\n".join(activas) if activas else "Ninguna")
    print("\n=== Habitaciones libres: ===")
    print(", ".join(libres) if libres else "Ninguna")
    print("\n=== Total vigente: $%.2f ===" % total)


def pedir_numero(mensaje):
    """Solicita un entero; retorna None si se deja la respuesta vacía.

    Parámetros:
        mensaje (str): Instrucción que verá el usuario.

    Retorna:
        int | None: Entero ingresado o None para cancelar.
    """
    while True:
        respuesta = input(mensaje).strip()
        if not respuesta:
            return None
        numero = validar_numero(respuesta)
        if numero is not None:
            return numero
        print("Ingrese un número entero válido o deje vacío para cancelar.")


def pedir_decimal(mensaje):
    """Solicita un decimal no negativo; vacío cancela la operación.

    Parámetros:
        mensaje (str): Instrucción que verá el usuario.

    Retorna:
        float | None: Decimal ingresado o None para cancelar.
    """
    while True:
        respuesta = input(mensaje).strip()
        if not respuesta:
            return None
        valor = validar_decimal(respuesta)
        if valor is not None:
            return valor
        print("Ingrese un número decimal igual o mayor que cero, o deje vacío.")


def pedir_numero_habitacion():
    """Solicita un número de habitación válido entre 1 y 8.

    Retorna:
        int | None: Habitación elegida o None para cancelar.
    """
    while True:
        numero = pedir_numero("Número de habitación (1-8, vacío para volver): ")
        if numero is None:
            return None
        if numero in HABITACIONES:
            return numero
        print("La habitación debe estar entre 1 y 8.")


def accion_registrar():
    """Solicita los datos al usuario y registra una reserva."""
    numero = pedir_numero_habitacion()
    if numero is None:
        return
    nombre = input("Nombre del huésped (vacío para volver): ").strip()
    if not nombre:
        print("Registro cancelado.")
        return

    while True:
        noches = pedir_numero("Cantidad de noches: ")
        if noches is None:
            print("Registro cancelado.")
            return
        if noches > 0:
            break
        print("La cantidad de noches debe ser mayor que cero.")

    cargo = pedir_decimal("Cargo adicional por noche: ")
    if cargo is None:
        print("Registro cancelado.")
        return
    registrar_reserva(numero, nombre, noches, cargo)


def accion_buscar():
    """Solicita una habitación y muestra sus datos."""
    numero = pedir_numero_habitacion()
    if numero is not None:
        buscar_por_habitacion(numero)


def accion_modificar():
    """Solicita una habitación y el nuevo nombre del huésped."""
    numero = pedir_numero_habitacion()
    if numero is None:
        return
    if HABITACIONES[numero]["estado"] == "LIBRE":
        print("No existe una reserva activa en esa habitación.")
        return

    nuevo_nombre = input("Nuevo nombre del huésped (vacío para volver): ").strip()
    if nuevo_nombre:
        modificar_huesped(numero, nuevo_nombre)
    else:
        print("Modificación cancelada.")


def accion_cancelar():
    """Solicita una habitación y cancela su reserva."""
    numero = pedir_numero_habitacion()
    if numero is not None:
        cancelar_reserva(numero)


def mostrar_menu():
    """Imprime las opciones disponibles en la terminal."""
    print("\n=== GRAN HOTEL - SISTEMA DE RESERVAS ===")
    print("1. Consultar disponibilidad")
    print("2. Registrar reserva")
    print("3. Buscar por habitación")
    print("4. Modificar huésped")
    print("5. Cancelar reserva")
    print("6. Ver resumen general")
    print("7. Salir")


def capturar_salida(funcion, *argumentos):
    """Ejecuta una función y captura el texto que imprime.

    Parámetros:
        funcion (callable): Función del sistema que se desea ejecutar.
        *argumentos: Argumentos que recibirá la función.

    Retorna:
        tuple: Resultado de la función y texto capturado.
    """
    salida = StringIO()
    with redirect_stdout(salida):
        resultado = funcion(*argumentos)
    return resultado, salida.getvalue().strip()


COLORES = {
    "fondo": "#F3F5F7",
    "blanco": "#FFFFFF",
    "texto": "#172436",
    "secundario": "#66758A",
    "borde": "#E1E6EC",
    "navy": "#101D2D",
    "navy_claro": "#1B2C41",
    "dorado": "#C9A96E",
    "dorado_claro": "#F6F0E4",
    "verde": "#2F8967",
    "verde_claro": "#E9F4EE",
    "rojo": "#B95151",
    "rojo_claro": "#F9ECEC",
    "azul": "#3E6E9C",
    "azul_claro": "#EAF1F8",
    "ambar": "#A87322",
    "ambar_claro": "#FBF3E4",
}

UI = {}
NAV_ITEMS = (
    ("dashboard", "⌂", "Dashboard"),
    ("disponibilidad", "▦", "Disponibilidad"),
    ("reserva", "＋", "Registrar reserva"),
    ("buscar", "⌕", "Buscar reserva"),
    ("modificar", "✎", "Modificar huésped"),
    ("cancelar", "×", "Cancelar reserva"),
    ("resumen", "≡", "Resumen general"),
)


def formatear_pesos(valor):
    """Devuelve un valor en pesos con separador de miles colombiano."""
    texto = format(float(valor), ",.2f")
    entero, decimales = texto.split(".")
    entero = entero.replace(",", ".")
    if decimales == "00":
        return "$" + entero
    return "$%s,%s" % (entero, decimales)


def crear_boton(contenedor, texto, comando, variante="principal", anchor="center"):
    """Crea un botón plano siguiendo la paleta visual de la aplicación."""
    estilos = {
        "principal": (COLORES["dorado"], COLORES["texto"], "#D8BB87"),
        "secundario": (COLORES["blanco"], COLORES["texto"], "#F2F4F6"),
        "peligro": (COLORES["rojo_claro"], COLORES["rojo"], "#F4DEDE"),
        "nav": (COLORES["navy"], "#CBD4DF", COLORES["navy_claro"]),
    }
    fondo, frente, hover = estilos[variante]
    boton = tk.Button(
        contenedor,
        text=texto,
        command=comando,
        bg=fondo,
        fg=frente,
        activebackground=hover,
        activeforeground=frente,
        relief="flat",
        bd=0,
        padx=14,
        pady=10,
        cursor="hand2",
        anchor=anchor,
        font=("Segoe UI", 9, "bold"),
        highlightthickness=0,
    )
    boton.bind("<Enter>", lambda _, widget=boton: widget.configure(bg=hover))
    boton.bind("<Leave>", lambda _, widget=boton: widget.configure(bg=fondo))
    return boton


def crear_tarjeta_contenido(contenedor, color=None, padding=18):
    """Crea una superficie blanca con borde discreto para agrupar contenido."""
    return tk.Frame(
        contenedor,
        bg=color or COLORES["blanco"],
        highlightbackground=COLORES["borde"],
        highlightthickness=1,
        padx=padding,
        pady=padding,
    )


def crear_titulo_seccion(contenedor, titulo, descripcion=None):
    """Agrega título y descripción a una sección."""
    marco = tk.Frame(contenedor, bg=contenedor.cget("bg"))
    marco.pack(fill="x", pady=(0, 12))
    tk.Label(
        marco,
        text=titulo,
        bg=contenedor.cget("bg"),
        fg=COLORES["texto"],
        font=("Segoe UI", 12, "bold"),
    ).pack(anchor="w")
    if descripcion:
        tk.Label(
            marco,
            text=descripcion,
            bg=contenedor.cget("bg"),
            fg=COLORES["secundario"],
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(3, 0))
    return marco


def crear_campo(contenedor, etiqueta, fila, columna=0, ancho=34, ayuda=None):
    """Crea una etiqueta y un campo de texto con estilo uniforme."""
    tk.Label(
        contenedor,
        text=etiqueta,
        bg=COLORES["blanco"],
        fg=COLORES["texto"],
        font=("Segoe UI", 9, "bold"),
    ).grid(row=fila, column=columna, sticky="w", pady=(12, 5))
    campo = ttk.Entry(contenedor, width=ancho, font=("Segoe UI", 10))
    campo.grid(row=fila + 1, column=columna, sticky="ew")
    if ayuda:
        tk.Label(
            contenedor,
            text=ayuda,
            bg=COLORES["blanco"],
            fg=COLORES["secundario"],
            font=("Segoe UI", 8),
        ).grid(row=fila + 2, column=columna, sticky="w", pady=(4, 0))
    return campo


def crear_campo_seleccion(contenedor, etiqueta, opciones, fila, valor=None):
    """Crea una lista desplegable estilizada."""
    tk.Label(
        contenedor,
        text=etiqueta,
        bg=COLORES["blanco"],
        fg=COLORES["texto"],
        font=("Segoe UI", 9, "bold"),
    ).grid(row=fila, column=0, sticky="w", pady=(12, 5))
    campo = ttk.Combobox(
        contenedor,
        values=opciones,
        state="readonly" if opciones else "disabled",
        font=("Segoe UI", 10),
    )
    campo.grid(row=fila + 1, column=0, sticky="ew")
    if opciones:
        elegido = str(valor) if valor in opciones or str(valor) in opciones else opciones[0]
        campo.set(elegido)
    return campo


def mostrar_mensaje(texto, tipo="info"):
    """Muestra avisos dentro de la ventana, sin abrir diálogos repetitivos."""
    marco = UI.get("feedback")
    if marco is None:
        return
    if not texto:
        marco.pack_forget()
        return
    temas = {
        "success": (COLORES["verde_claro"], COLORES["verde"]),
        "error": (COLORES["rojo_claro"], COLORES["rojo"]),
        "warning": (COLORES["ambar_claro"], COLORES["ambar"]),
        "info": (COLORES["azul_claro"], COLORES["azul"]),
    }
    fondo, frente = temas.get(tipo, temas["info"])
    UI["feedback_label"].configure(text=texto, bg=fondo, fg=frente)
    marco.configure(bg=fondo)
    marco.pack(fill="x", padx=28, pady=(0, 12), before=UI["page_region"])


def obtener_resumen():
    """Obtiene el resumen de las funciones del sistema sin imprimirlo."""
    resultado, _ = capturar_salida(calcular_resumen)
    return resultado


def crear_tarjeta_metrica(contenedor, titulo, clave, color):
    """Crea una tarjeta de indicador y registra su etiqueta de valor."""
    tarjeta = crear_tarjeta_contenido(contenedor, padding=12)
    tk.Label(
        tarjeta,
        text=titulo.upper(),
        bg=COLORES["blanco"],
        fg=COLORES["secundario"],
        font=("Segoe UI", 8, "bold"),
    ).pack(anchor="w")
    valor = tk.Label(
        tarjeta,
        text="—",
        bg=COLORES["blanco"],
        fg=color,
        font=("Segoe UI", 19, "bold"),
    )
    valor.pack(anchor="w", pady=(7, 0))
    RESUMEN_GUI[clave] = valor
    return tarjeta


def crear_tarjetas_metricas(contenedor, incluir_ocupacion=True):
    """Presenta los indicadores principales de reservas y habitaciones."""
    claves = [
        ("Reservas activas", "activas", COLORES["texto"]),
        ("Habitaciones disponibles", "libres", COLORES["verde"]),
    ]
    if incluir_ocupacion:
        claves.append(("Ocupación", "ocupacion", COLORES["azul"]))
    claves.append(("Valor vigente", "total", COLORES["ambar"]))

    fila = tk.Frame(contenedor, bg=contenedor.cget("bg"))
    fila.pack(fill="x", pady=(0, 18))
    for columna, (titulo, clave, color) in enumerate(claves):
        tarjeta = crear_tarjeta_metrica(fila, titulo, clave, color)
        tarjeta.grid(row=0, column=columna, sticky="nsew", padx=(0, 10))
        fila.columnconfigure(columna, weight=1, uniform="metricas")


def actualizar_interfaz():
    """Actualiza tarjetas, indicadores y datos dependientes de habitaciones."""
    activas, libres, total = obtener_resumen()
    valores = {
        "activas": str(activas),
        "libres": str(libres),
        "ocupacion": "%d%%" % round((activas / len(HABITACIONES)) * 100),
        "total": formatear_pesos(total),
    }
    for clave, etiqueta in RESUMEN_GUI.items():
        if clave in valores:
            etiqueta.configure(text=valores[clave])

    for numero, widgets in TARJETAS_HABITACION.items():
        datos = HABITACIONES[numero]
        ocupada = datos["estado"] == "OCUPADA"
        widgets["marco"].configure(
            highlightbackground=COLORES["rojo"] if ocupada else COLORES["borde"]
        )
        widgets["estado"].configure(
            text="OCUPADA" if ocupada else "LIBRE",
            bg=COLORES["rojo_claro"] if ocupada else COLORES["verde_claro"],
            fg=COLORES["rojo"] if ocupada else COLORES["verde"],
        )
        widgets["huesped"].configure(
            text=datos["nombre"] if ocupada else "Disponible para reservar",
            fg=COLORES["texto"] if ocupada else COLORES["secundario"],
        )
        widgets["detalle"].configure(
            text=(
                "%d noches · Total %s"
                % (datos["noches"], formatear_pesos(datos["total"]))
                if ocupada
                else "Selecciona para consultar detalles"
            )
        )
        widgets["tarifa"].configure(
            text="%s por noche" % formatear_pesos(datos["tarifa"])
        )
        if ocupada:
            comando = lambda numero_habitacion=numero: accion_modificar_huesped(
                numero_habitacion
            )
            texto_accion = "Modificar"
        else:
            comando = lambda numero_habitacion=numero: abrir_formulario_reserva(
                numero_habitacion
            )
            texto_accion = "Reservar"
        widgets["accion"].configure(text=texto_accion, command=comando)


def crear_tarjeta_habitacion(contenedor, numero):
    """Crea una tarjeta con número, estado, huésped y tarifa de una habitación."""
    tarjeta = tk.Frame(
        contenedor,
        bg=COLORES["blanco"],
        highlightbackground=COLORES["borde"],
        highlightthickness=1,
        padx=15,
        pady=9,
    )
    encabezado = tk.Frame(tarjeta, bg=COLORES["blanco"])
    encabezado.pack(fill="x")
    tk.Label(
        encabezado,
        text="HABITACIÓN %02d" % numero,
        bg=COLORES["blanco"],
        fg=COLORES["texto"],
        font=("Segoe UI", 10, "bold"),
    ).pack(side="left")
    estado = tk.Label(
        encabezado,
        text="",
        padx=8,
        pady=3,
        font=("Segoe UI", 8, "bold"),
    )
    estado.pack(side="right")

    huesped = tk.Label(
        tarjeta,
        text="",
        bg=COLORES["blanco"],
        fg=COLORES["texto"],
        anchor="w",
        font=("Segoe UI", 10),
        wraplength=220,
    )
    huesped.pack(fill="x", pady=(9, 2))
    detalle = tk.Label(
        tarjeta,
        text="",
        bg=COLORES["blanco"],
        fg=COLORES["secundario"],
        anchor="w",
        font=("Segoe UI", 9),
    )
    detalle.pack(fill="x", pady=(0, 5))
    tarifa = tk.Label(
        tarjeta,
        text="",
        bg=COLORES["blanco"],
        fg=COLORES["ambar"],
        anchor="w",
        font=("Segoe UI", 9, "bold"),
    )
    tarifa.pack(fill="x", pady=(0, 6))
    acciones = tk.Frame(tarjeta, bg=COLORES["blanco"])
    acciones.pack(fill="x")
    boton_detalle = crear_boton(
        acciones,
        "Ver detalle",
        lambda numero_habitacion=numero: accion_buscar_habitacion(
            numero_habitacion
        ),
        variante="secundario",
    )
    boton_detalle.configure(pady=6, padx=11, font=("Segoe UI", 8, "bold"))
    boton_detalle.pack(side="left")
    accion = crear_boton(acciones, "Reservar", lambda: None)
    accion.configure(pady=6, padx=11, font=("Segoe UI", 8, "bold"))
    accion.pack(side="right")

    TARJETAS_HABITACION[numero] = {
        "marco": tarjeta,
        "estado": estado,
        "huesped": huesped,
        "detalle": detalle,
        "tarifa": tarifa,
        "accion": accion,
    }
    return tarjeta


def crear_seccion_habitaciones(contenedor, titulo, numeros):
    """Agrega tarjetas de habitaciones de una categoría a la vista."""
    tk.Label(
        contenedor,
        text=titulo,
        bg=contenedor.cget("bg"),
        fg=COLORES["texto"],
        font=("Segoe UI", 11, "bold"),
    ).pack(anchor="w", pady=(2, 6))
    cuadrícula = tk.Frame(contenedor, bg=contenedor.cget("bg"))
    cuadrícula.pack(fill="x", pady=(0, 8))
    for columna, numero in enumerate(numeros):
        cuadrícula.columnconfigure(columna, weight=1, uniform="habitaciones")
        crear_tarjeta_habitacion(cuadrícula, numero).grid(
            row=0, column=columna, sticky="nsew", padx=(0, 10)
        )


def crear_tablero_habitaciones(contenedor):
    """Muestra habitaciones estándar y especiales en cuadrículas separadas."""
    crear_seccion_habitaciones(
        contenedor,
        "ESTÁNDAR  ·  %s por noche" % formatear_pesos(90000),
        range(1, 5),
    )
    crear_seccion_habitaciones(
        contenedor,
        "ESPECIALES  ·  %s por noche" % formatear_pesos(140000),
        range(5, 9),
    )


def crear_dashboard(contenedor):
    """Construye el dashboard principal con indicadores y habitaciones."""
    introduccion = tk.Frame(contenedor, bg=COLORES["fondo"])
    introduccion.pack(fill="x", pady=(0, 14))
    tk.Label(
        introduccion,
        text="Estado de la operación",
        bg=COLORES["fondo"],
        fg=COLORES["texto"],
        font=("Segoe UI", 14, "bold"),
    ).pack(anchor="w")
    tk.Label(
        introduccion,
        text="Vista rápida de las reservas, disponibilidad y tarifas del hotel.",
        bg=COLORES["fondo"],
        fg=COLORES["secundario"],
        font=("Segoe UI", 9),
    ).pack(anchor="w", pady=(3, 0))

    crear_tarjetas_metricas(contenedor)
    tk.Label(
        contenedor,
        text="INVENTARIO DE HABITACIONES",
        bg=COLORES["fondo"],
        fg=COLORES["secundario"],
        font=("Segoe UI", 8, "bold"),
    ).pack(anchor="w", pady=(0, 8))
    crear_tablero_habitaciones(contenedor)


def crear_pagina_disponibilidad(contenedor):
    """Construye una vista dedicada al inventario y ocupación."""
    crear_tarjetas_metricas(contenedor, incluir_ocupacion=False)
    tk.Label(
        contenedor,
        text="Selecciona una habitación para consultar su reserva o iniciar una nueva.",
        bg=COLORES["fondo"],
        fg=COLORES["secundario"],
        font=("Segoe UI", 9),
    ).pack(anchor="w", pady=(0, 14))
    crear_tablero_habitaciones(contenedor)


def crear_pagina_reserva(contenedor, habitacion_preseleccionada=None):
    """Presenta un formulario integrado para registrar una reserva."""
    disponibles = [
        str(numero)
        for numero, datos in HABITACIONES.items()
        if datos["estado"] == "LIBRE"
    ]
    if not disponibles:
        mostrar_mensaje(
            "No hay habitaciones disponibles. Cancela o modifica una reserva existente.",
            "warning",
        )
        crear_boton(
            contenedor,
            "Ir al resumen general",
            accion_mostrar_resumen,
            variante="secundario",
        ).pack(anchor="w")
        return

    columnas = tk.Frame(contenedor, bg=COLORES["fondo"])
    columnas.pack(fill="both", expand=True)
    formulario = crear_tarjeta_contenido(columnas, padding=24)
    formulario.pack(side="left", fill="both", expand=True, padx=(0, 16))
    apoyo = tk.Frame(
        columnas,
        bg=COLORES["navy"],
        padx=22,
        pady=22,
        width=260,
    )
    apoyo.pack(side="right", fill="y")
    apoyo.pack_propagate(False)

    tk.Label(
        formulario,
        text="Datos de la estadía",
        bg=COLORES["blanco"],
        fg=COLORES["texto"],
        font=("Segoe UI", 14, "bold"),
    ).grid(row=0, column=0, sticky="w")
    tk.Label(
        formulario,
        text="Elige una habitación libre e ingresa la información del huésped.",
        bg=COLORES["blanco"],
        fg=COLORES["secundario"],
        font=("Segoe UI", 9),
    ).grid(row=1, column=0, sticky="w", pady=(4, 8))

    tk.Label(
        formulario,
        text="Habitación disponible",
        bg=COLORES["blanco"],
        fg=COLORES["texto"],
        font=("Segoe UI", 9, "bold"),
    ).grid(row=2, column=0, sticky="w", pady=(13, 5))
    campo_habitacion = ttk.Combobox(
        formulario,
        values=disponibles,
        state="readonly",
        font=("Segoe UI", 10),
    )
    campo_habitacion.grid(row=3, column=0, sticky="ew")
    campo_habitacion.set(
        str(habitacion_preseleccionada)
        if habitacion_preseleccionada is not None
        and str(habitacion_preseleccionada) in disponibles
        else disponibles[0]
    )
    formulario.columnconfigure(0, weight=1)

    campo_nombre = crear_campo(formulario, "Nombre del huésped", 4)
    campo_noches = crear_campo(
        formulario,
        "Cantidad de noches",
        7,
        ayuda="El descuento del 10 % se aplica desde cinco noches.",
    )
    campo_cargo = crear_campo(
        formulario,
        "Cargo adicional por noche",
        10,
        ayuda="Escribe 0 si no aplica. Se acepta coma o punto decimal.",
    )
    campo_cargo.insert(0, "0")

    campos = {
        "habitacion": campo_habitacion,
        "nombre": campo_nombre,
        "noches": campo_noches,
        "cargo": campo_cargo,
    }
    crear_boton(
        formulario,
        "REGISTRAR RESERVA",
        lambda: confirmar_reserva(campos),
        variante="principal",
    ).grid(row=13, column=0, sticky="ew", pady=(22, 0))
    campo_nombre.focus_set()

    tk.Label(
        apoyo,
        text="DETALLES DE TARIFA",
        bg=COLORES["navy"],
        fg=COLORES["dorado"],
        font=("Segoe UI", 8, "bold"),
    ).pack(anchor="w")
    tk.Label(
        apoyo,
        text="Habitaciones 1 a 4",
        bg=COLORES["navy"],
        fg="#D9E1E9",
        font=("Segoe UI", 9),
    ).pack(anchor="w", pady=(18, 3))
    tk.Label(
        apoyo,
        text=formatear_pesos(90000) + " / noche",
        bg=COLORES["navy"],
        fg="#FFFFFF",
        font=("Segoe UI", 13, "bold"),
    ).pack(anchor="w")
    tk.Label(
        apoyo,
        text="Habitaciones 5 a 8",
        bg=COLORES["navy"],
        fg="#D9E1E9",
        font=("Segoe UI", 9),
    ).pack(anchor="w", pady=(20, 3))
    tk.Label(
        apoyo,
        text=formatear_pesos(140000) + " / noche",
        bg=COLORES["navy"],
        fg="#FFFFFF",
        font=("Segoe UI", 13, "bold"),
    ).pack(anchor="w")
    tk.Frame(apoyo, bg="#344457", height=1).pack(fill="x", pady=20)
    tk.Label(
        apoyo,
        text="Beneficio de estadía",
        bg=COLORES["navy"],
        fg=COLORES["dorado"],
        font=("Segoe UI", 9, "bold"),
    ).pack(anchor="w")
    tk.Label(
        apoyo,
        text="Las estadías de cinco noches o más reciben 10 % de descuento sobre el alojamiento.",
        bg=COLORES["navy"],
        fg="#CBD4DF",
        font=("Segoe UI", 9),
        wraplength=210,
        justify="left",
    ).pack(anchor="w", pady=(7, 0))


def confirmar_reserva(campos):
    """Valida el formulario y registra la reserva con la función existente."""
    numero = validar_numero(campos["habitacion"].get())
    noches = validar_numero(campos["noches"].get())
    cargo = validar_decimal(campos["cargo"].get())
    nombre = campos["nombre"].get().strip()

    if numero is None or numero not in HABITACIONES:
        mostrar_mensaje("Selecciona una habitación válida.", "error")
        return
    if noches is None or noches <= 0:
        mostrar_mensaje("La cantidad de noches debe ser mayor que cero.", "error")
        return
    if cargo is None:
        mostrar_mensaje("El cargo adicional debe ser un valor igual o mayor que cero.", "error")
        return
    if not nombre:
        mostrar_mensaje("El nombre del huésped no puede estar vacío.", "error")
        return

    registrada, texto = capturar_salida(
        registrar_reserva, numero, nombre, noches, cargo
    )
    if not registrada:
        mostrar_mensaje(texto, "error")
        return

    actualizar_interfaz()
    mostrar_pagina("dashboard")
    mostrar_mensaje(texto, "success")


def crear_pagina_busqueda(contenedor, habitacion_preseleccionada=None):
    """Permite consultar los datos actuales de una habitación."""
    tarjeta = crear_tarjeta_contenido(contenedor, padding=22)
    tarjeta.pack(fill="x", pady=(0, 16))
    crear_titulo_seccion(
        tarjeta,
        "Consulta por habitación",
        "Busca el estado, huésped, noches y valor vigente de una reserva.",
    )
    controles = tk.Frame(tarjeta, bg=COLORES["blanco"])
    controles.pack(fill="x")
    tk.Label(
        controles,
        text="Número de habitación",
        bg=COLORES["blanco"],
        fg=COLORES["texto"],
        font=("Segoe UI", 9, "bold"),
    ).pack(side="left", padx=(0, 12))
    selector = ttk.Combobox(
        controles,
        values=[str(numero) for numero in HABITACIONES],
        state="readonly",
        width=12,
        font=("Segoe UI", 10),
    )
    selector.pack(side="left", padx=(0, 12))
    numero_preseleccionado = validar_numero(habitacion_preseleccionada)
    selector.set(
        str(numero_preseleccionado)
        if numero_preseleccionado in HABITACIONES
        else "1"
    )
    crear_boton(
        controles,
        "CONSULTAR",
        lambda: mostrar_resultado_busqueda(selector.get()),
        variante="principal",
    ).pack(side="left")

    resultado = tk.Frame(contenedor, bg=COLORES["fondo"])
    resultado.pack(fill="x")
    UI["resultado_busqueda"] = resultado
    if habitacion_preseleccionada is not None:
        mostrar_resultado_busqueda(habitacion_preseleccionada)
    else:
        tk.Label(
            resultado,
            text="El resultado de la consulta aparecerá aquí.",
            bg=COLORES["fondo"],
            fg=COLORES["secundario"],
            font=("Segoe UI", 9),
        ).pack(anchor="w")


def mostrar_resultado_busqueda(valor):
    """Consulta una habitación y presenta sus datos en una tarjeta."""
    numero = validar_numero(valor)
    if numero is None or numero not in HABITACIONES:
        mostrar_mensaje("Selecciona una habitación entre 1 y 8.", "error")
        return
    datos, texto = capturar_salida(buscar_por_habitacion, numero)
    if datos is None:
        mostrar_mensaje(texto, "error")
        return

    resultado = UI.get("resultado_busqueda")
    if resultado is None:
        return
    for widget in resultado.winfo_children():
        widget.destroy()
    tarjeta = crear_tarjeta_contenido(resultado, padding=22)
    tarjeta.pack(fill="x")
    ocupada = datos["estado"] == "OCUPADA"
    tk.Label(
        tarjeta,
        text="HABITACIÓN %02d" % numero,
        bg=COLORES["blanco"],
        fg=COLORES["texto"],
        font=("Segoe UI", 15, "bold"),
    ).pack(anchor="w")
    estado_texto = "OCUPADA" if ocupada else "LIBRE"
    estado_color = COLORES["rojo"] if ocupada else COLORES["verde"]
    tk.Label(
        tarjeta,
        text=estado_texto,
        bg=COLORES["rojo_claro"] if ocupada else COLORES["verde_claro"],
        fg=estado_color,
        padx=9,
        pady=4,
        font=("Segoe UI", 8, "bold"),
    ).pack(anchor="w", pady=(8, 15))

    detalles = [
        ("Tarifa por noche", formatear_pesos(datos["tarifa"])),
        (
            "Categoría",
            "Estándar" if numero <= 4 else "Especial",
        ),
    ]
    if ocupada:
        detalles.extend(
            [
                ("Huésped", datos["nombre"]),
                ("Noches", str(datos["noches"])),
                (
                    "Cargo adicional por noche",
                    formatear_pesos(datos["cargo_adicional"]),
                ),
                ("Total vigente", formatear_pesos(datos["total"])),
            ]
        )
    else:
        detalles.append(("Estado", "Disponible para reservar"))

    for etiqueta, valor_detalle in detalles:
        fila = tk.Frame(tarjeta, bg=COLORES["blanco"])
        fila.pack(fill="x", pady=4)
        tk.Label(
            fila,
            text=etiqueta,
            bg=COLORES["blanco"],
            fg=COLORES["secundario"],
            font=("Segoe UI", 9),
        ).pack(side="left")
        tk.Label(
            fila,
            text=valor_detalle,
            bg=COLORES["blanco"],
            fg=COLORES["texto"],
            font=("Segoe UI", 9, "bold"),
        ).pack(side="right")

    if not ocupada:
        crear_boton(
            tarjeta,
            "REGISTRAR ESTA HABITACIÓN",
            lambda: abrir_formulario_reserva(numero),
            variante="principal",
        ).pack(anchor="w", pady=(16, 0))


def crear_pagina_modificacion(contenedor, habitacion_preseleccionada=None):
    """Presenta el nombre actual y permite modificarlo en la misma vista."""
    ocupadas = [
        str(numero)
        for numero, datos in HABITACIONES.items()
        if datos["estado"] == "OCUPADA"
    ]
    tarjeta = crear_tarjeta_contenido(contenedor, padding=24)
    tarjeta.pack(fill="x")
    crear_titulo_seccion(
        tarjeta,
        "Actualizar huésped",
        "El sistema conservará la reserva y actualizará únicamente el nombre.",
    )
    formulario = tk.Frame(tarjeta, bg=COLORES["blanco"])
    formulario.pack(fill="x")
    selector = crear_campo_seleccion(
        formulario,
        "Habitación ocupada",
        ocupadas,
        0,
        habitacion_preseleccionada,
    )
    selector.bind(
        "<<ComboboxSelected>>",
        lambda _: actualizar_huesped_actual(selector.get()),
    )
    etiqueta_actual = tk.Label(
        formulario,
        text="",
        bg=COLORES["blanco"],
        fg=COLORES["secundario"],
        font=("Segoe UI", 10),
    )
    etiqueta_actual.grid(row=2, column=0, sticky="w", pady=(14, 2))
    campo_nombre = crear_campo(formulario, "Nuevo nombre", 3)
    formulario.columnconfigure(0, weight=1)
    boton_guardar = crear_boton(
        formulario,
        "GUARDAR CAMBIO",
        lambda: guardar_modificacion_huesped(
            selector.get(), campo_nombre.get()
        ),
        variante="principal",
    )
    boton_guardar.grid(row=6, column=0, sticky="ew", pady=(20, 0))
    UI["modificar_selector"] = selector
    UI["modificar_actual"] = etiqueta_actual
    UI["modificar_nombre"] = campo_nombre
    UI["modificar_boton"] = boton_guardar
    if ocupadas:
        actualizar_huesped_actual(selector.get())
        campo_nombre.focus_set()
    else:
        etiqueta_actual.configure(text="No hay reservas activas para modificar.")
        campo_nombre.configure(state="disabled")
        UI["modificar_boton"].configure(state="disabled")


def actualizar_huesped_actual(valor):
    """Refresca la información del huésped seleccionado."""
    numero = validar_numero(valor)
    if numero is None or numero not in HABITACIONES:
        return
    datos = HABITACIONES[numero]
    UI["modificar_actual"].configure(
        text="Nombre actual: %s" % datos["nombre"]
    )
    UI["modificar_nombre"].delete(0, "end")
    UI["modificar_nombre"].insert(0, datos["nombre"])


def guardar_modificacion_huesped(valor_numero, nuevo_nombre):
    """Modifica el huésped y muestra su nombre anterior y actualizado."""
    numero = validar_numero(valor_numero)
    nombre = str(nuevo_nombre).strip()
    if numero is None or numero not in HABITACIONES:
        mostrar_mensaje("Selecciona una habitación válida.", "error")
        return
    nombre_anterior = HABITACIONES[numero]["nombre"]
    actualizado, texto = capturar_salida(
        modificar_huesped, numero, nombre
    )
    if not actualizado:
        mostrar_mensaje(texto, "error")
        return
    actualizar_interfaz()
    mostrar_pagina("modificar", numero)
    mostrar_mensaje(
        "Huésped actualizado: %s  →  %s" % (nombre_anterior, nombre),
        "success",
    )


def crear_pagina_cancelacion(contenedor, habitacion_preseleccionada=None):
    """Presenta la reserva seleccionada y una confirmación antes de cancelarla."""
    ocupadas = [
        str(numero)
        for numero, datos in HABITACIONES.items()
        if datos["estado"] == "OCUPADA"
    ]
    tarjeta = crear_tarjeta_contenido(contenedor, padding=24)
    tarjeta.pack(fill="x")
    crear_titulo_seccion(
        tarjeta,
        "Cancelar una reserva",
        "Revisa los datos antes de liberar la habitación.",
    )
    contenido = tk.Frame(tarjeta, bg=COLORES["blanco"])
    contenido.pack(fill="x")
    selector = crear_campo_seleccion(
        contenido,
        "Habitación con reserva activa",
        ocupadas,
        0,
        habitacion_preseleccionada,
    )
    selector.bind(
        "<<ComboboxSelected>>",
        lambda _: mostrar_detalle_cancelacion(selector.get()),
    )
    detalle = tk.Frame(contenido, bg=COLORES["blanco"])
    detalle.grid(row=2, column=0, sticky="ew", pady=(16, 0))
    confirmacion = tk.Frame(contenido, bg=COLORES["blanco"])
    confirmacion.grid(row=3, column=0, sticky="ew")
    contenido.columnconfigure(0, weight=1)
    UI["cancelar_selector"] = selector
    UI["cancelar_detalle"] = detalle
    UI["cancelar_confirmacion"] = confirmacion
    if ocupadas:
        mostrar_detalle_cancelacion(selector.get())
    else:
        tk.Label(
            detalle,
            text="No hay reservas activas para cancelar.",
            bg=COLORES["blanco"],
            fg=COLORES["secundario"],
            font=("Segoe UI", 10),
        ).pack(anchor="w")


def mostrar_detalle_cancelacion(valor):
    """Muestra huésped y total de la reserva antes de confirmarla."""
    numero = validar_numero(valor)
    if numero is None or numero not in HABITACIONES:
        return
    datos = HABITACIONES[numero]
    detalle = UI["cancelar_detalle"]
    for widget in detalle.winfo_children():
        widget.destroy()
    if datos["estado"] != "OCUPADA":
        tk.Label(
            detalle,
            text="Esta habitación no tiene una reserva activa.",
            bg=COLORES["blanco"],
            fg=COLORES["rojo"],
            font=("Segoe UI", 10),
        ).pack(anchor="w")
        return

    for texto in (
        "Huésped: %s" % datos["nombre"],
        "Estadía: %d noches" % datos["noches"],
        "Total vigente: %s" % formatear_pesos(datos["total"]),
    ):
        tk.Label(
            detalle,
            text=texto,
            bg=COLORES["blanco"],
            fg=COLORES["texto"],
            font=("Segoe UI", 10),
        ).pack(anchor="w", pady=2)
    confirmacion = UI["cancelar_confirmacion"]
    for widget in confirmacion.winfo_children():
        widget.destroy()
    crear_boton(
        confirmacion,
        "SOLICITAR CANCELACIÓN",
        lambda: preparar_confirmacion_cancelacion(numero),
        variante="peligro",
    ).pack(anchor="w", pady=(16, 0))


def preparar_confirmacion_cancelacion(numero):
    """Pide confirmación inline antes de liberar la habitación."""
    confirmacion = UI["cancelar_confirmacion"]
    for widget in confirmacion.winfo_children():
        widget.destroy()
    aviso = tk.Frame(confirmacion, bg=COLORES["ambar_claro"], padx=14, pady=12)
    aviso.pack(fill="x", pady=(14, 0))
    tk.Label(
        aviso,
        text="¿Confirmas cancelar la reserva de %s en la habitación %d?"
        % (HABITACIONES[numero]["nombre"], numero),
        bg=COLORES["ambar_claro"],
        fg=COLORES["ambar"],
        font=("Segoe UI", 9, "bold"),
        wraplength=520,
        justify="left",
    ).pack(anchor="w")
    acciones = tk.Frame(aviso, bg=COLORES["ambar_claro"])
    acciones.pack(anchor="w", pady=(10, 0))
    crear_boton(
        acciones,
        "Sí, cancelar reserva",
        lambda: confirmar_cancelacion_reserva(numero),
        variante="peligro",
    ).pack(side="left", padx=(0, 8))
    crear_boton(
        acciones,
        "Conservar reserva",
        lambda: mostrar_detalle_cancelacion(numero),
        variante="secundario",
    ).pack(side="left")


def confirmar_cancelacion_reserva(numero):
    """Cancela la reserva usando la función de negocio y refresca el panel."""
    cancelada, texto = capturar_salida(cancelar_reserva, numero)
    if not cancelada:
        mostrar_mensaje(texto, "error")
        return
    actualizar_interfaz()
    mostrar_pagina("dashboard")
    mostrar_mensaje("La reserva fue cancelada y la habitación quedó libre.", "success")


def crear_pagina_resumen(contenedor):
    """Organiza indicadores, ocupación, reservas activas y habitaciones libres."""
    activas, libres, _ = obtener_resumen()
    crear_tarjetas_metricas(contenedor)
    distribucion = crear_tarjeta_contenido(contenedor, padding=20)
    distribucion.pack(fill="x", pady=(0, 16))
    crear_titulo_seccion(
        distribucion,
        "Ocupación del hotel",
        "Distribución actual de habitaciones ocupadas y disponibles.",
    )
    barra_fondo = tk.Frame(distribucion, bg=COLORES["borde"], height=12)
    barra_fondo.pack(fill="x", pady=(5, 9))
    barra_fondo.pack_propagate(False)
    proporcion = activas / len(HABITACIONES) if HABITACIONES else 0
    progreso = tk.Frame(
        barra_fondo,
        bg=COLORES["dorado"],
        height=12,
    )
    progreso.place(relx=0, rely=0, relwidth=proporcion, relheight=1)
    tk.Label(
        distribucion,
        text="%d de %d habitaciones ocupadas  ·  %d disponibles"
        % (activas, len(HABITACIONES), libres),
        bg=COLORES["blanco"],
        fg=COLORES["secundario"],
        font=("Segoe UI", 9),
    ).pack(anchor="w")

    columnas = tk.Frame(contenedor, bg=COLORES["fondo"])
    columnas.pack(fill="both", expand=True)
    reservas = crear_tarjeta_contenido(columnas, padding=18)
    reservas.pack(side="left", fill="both", expand=True, padx=(0, 12))
    disponibles = crear_tarjeta_contenido(columnas, padding=18)
    disponibles.pack(side="left", fill="both", expand=True)
    crear_titulo_seccion(reservas, "Reservas activas")
    crear_titulo_seccion(disponibles, "Habitaciones disponibles")

    cantidad_reservas = 0
    for numero, datos in HABITACIONES.items():
        if datos["estado"] != "OCUPADA":
            continue
        cantidad_reservas += 1
        tk.Label(
            reservas,
            text="HAB. %02d  ·  %s" % (numero, datos["nombre"]),
            bg=COLORES["blanco"],
            fg=COLORES["texto"],
            font=("Segoe UI", 9, "bold"),
            anchor="w",
        ).pack(fill="x", pady=(4, 1))
        tk.Label(
            reservas,
            text="%d noches  ·  %s" % (
                datos["noches"],
                formatear_pesos(datos["total"]),
            ),
            bg=COLORES["blanco"],
            fg=COLORES["secundario"],
            font=("Segoe UI", 8),
            anchor="w",
        ).pack(fill="x", pady=(0, 5))
    if not cantidad_reservas:
        tk.Label(
            reservas,
            text="Aún no hay reservas activas.",
            bg=COLORES["blanco"],
            fg=COLORES["secundario"],
            font=("Segoe UI", 9),
        ).pack(anchor="w")

    numeros_libres = [
        str(numero)
        for numero, datos in HABITACIONES.items()
        if datos["estado"] == "LIBRE"
    ]
    tk.Label(
        disponibles,
        text=", ".join(numeros_libres) if numeros_libres else "Ninguna",
        bg=COLORES["blanco"],
        fg=COLORES["verde"] if numeros_libres else COLORES["secundario"],
        font=("Segoe UI", 11, "bold"),
        wraplength=330,
        justify="left",
    ).pack(anchor="w")
    tk.Label(
        disponibles,
        text="Habitaciones 1–4: %s por noche\nHabitaciones 5–8: %s por noche"
        % (formatear_pesos(90000), formatear_pesos(140000)),
        bg=COLORES["blanco"],
        fg=COLORES["secundario"],
        font=("Segoe UI", 9),
        justify="left",
    ).pack(anchor="w", pady=(13, 0))


def crear_pagina_informacion(contenedor):
    """Presenta la identidad del producto y los datos académicos."""
    portada = tk.Frame(
        contenedor,
        bg=COLORES["navy"],
        padx=28,
        pady=24,
    )
    portada.pack(fill="x", pady=(0, 16))
    tk.Label(
        portada,
        text="GH",
        bg=COLORES["navy_claro"],
        fg=COLORES["dorado"],
        font=("Segoe UI", 22, "bold"),
        padx=14,
        pady=8,
    ).pack(side="left", padx=(0, 18))
    identidad = tk.Frame(portada, bg=COLORES["navy"])
    identidad.pack(side="left", fill="x", expand=True)
    tk.Label(
        identidad,
        text="GRAN HOTEL",
        bg=COLORES["navy"],
        fg="#FFFFFF",
        font=("Segoe UI", 19, "bold"),
    ).pack(anchor="w")
    tk.Label(
        identidad,
        text="Sistema académico de gestión de reservas de hospedaje",
        bg=COLORES["navy"],
        fg="#CBD4DF",
        font=("Segoe UI", 9),
    ).pack(anchor="w", pady=(3, 0))

    datos = (
        ("Desarrollador", "Miguel Medina"),
        ("Institución", "Universidad de Caldas"),
        ("Facultad", "Facultad de Inteligencia Artificial e Ingenierías"),
        ("Programa", "Ingeniería en Informática"),
        ("Asignatura", "Fundamentos de Programación"),
        ("Año", "2026"),
    )
    tarjeta = crear_tarjeta_contenido(contenedor, padding=22)
    tarjeta.pack(fill="x")
    crear_titulo_seccion(
        tarjeta,
        "Información del sistema",
        "Identidad académica y alcance del producto.",
    )
    for etiqueta, valor in datos:
        fila = tk.Frame(tarjeta, bg=COLORES["blanco"])
        fila.pack(fill="x", pady=7)
        tk.Label(
            fila,
            text=etiqueta,
            bg=COLORES["blanco"],
            fg=COLORES["secundario"],
            font=("Segoe UI", 9),
            width=18,
            anchor="w",
        ).pack(side="left")
        tk.Label(
            fila,
            text=valor,
            bg=COLORES["blanco"],
            fg=COLORES["texto"],
            font=("Segoe UI", 9, "bold"),
            anchor="w",
        ).pack(side="left", fill="x", expand=True)

    descripcion = crear_tarjeta_contenido(contenedor, padding=22)
    descripcion.pack(fill="x", pady=(16, 0))
    crear_titulo_seccion(descripcion, "Propósito")
    tk.Label(
        descripcion,
        text=(
            "GRAN HOTEL permite consultar disponibilidad y tarifas, registrar "
            "reservas, calcular descuentos, actualizar huéspedes, cancelar "
            "reservas y revisar el resumen de ocupación."
        ),
        bg=COLORES["blanco"],
        fg=COLORES["secundario"],
        font=("Segoe UI", 10),
        wraplength=760,
        justify="left",
    ).pack(anchor="w")


def actualizar_encabezado(pagina):
    """Actualiza el módulo y la descripción mostrados en el encabezado."""
    encabezados = {
        "dashboard": (
            "Dashboard",
            "Resumen operativo de GRAN HOTEL",
        ),
        "disponibilidad": (
            "Disponibilidad de habitaciones",
            "Inventario, estado y tarifas del hotel",
        ),
        "reserva": (
            "Registrar reserva",
            "Registra una nueva estadía",
        ),
        "buscar": (
            "Buscar reserva",
            "Consulta una habitación y su información vigente",
        ),
        "modificar": (
            "Modificar huésped",
            "Actualiza el nombre de una reserva activa",
        ),
        "cancelar": (
            "Cancelar reserva",
            "Revisa la reserva y confirma antes de liberar la habitación",
        ),
        "resumen": (
            "Resumen general",
            "Ocupación, disponibilidad y valor vigente",
        ),
        "informacion": (
            "Información del sistema",
            "Identidad de producto y datos académicos",
        ),
    }
    titulo, descripcion = encabezados[pagina]
    UI["header_titulo"].configure(text=titulo)
    UI["header_descripcion"].configure(text=descripcion)


def mostrar_pagina(pagina, numero=None):
    """Cambia el módulo visible y actualiza el elemento activo del menú."""
    UI["pagina_actual"] = pagina
    mostrar_mensaje("")
    actualizar_encabezado(pagina)
    for clave, boton in UI["nav_buttons"].items():
        seleccionado = clave == pagina
        boton.configure(
            bg=COLORES["navy_claro"] if seleccionado else COLORES["navy"],
            fg="#FFFFFF" if seleccionado else "#CBD4DF",
            font=("Segoe UI", 9, "bold" if seleccionado else "normal"),
        )
        boton.unbind("<Enter>")
        boton.unbind("<Leave>")
        color_base = COLORES["navy_claro"] if seleccionado else COLORES["navy"]
        if not seleccionado:
            boton.bind(
                "<Enter>",
                lambda _, widget=boton: widget.configure(
                    bg=COLORES["navy_claro"]
                ),
            )
            boton.bind(
                "<Leave>",
                lambda _, widget=boton, color=color_base: widget.configure(
                    bg=color
                ),
            )

    for widget in UI["page_container"].winfo_children():
        widget.destroy()
    TARJETAS_HABITACION.clear()
    RESUMEN_GUI.clear()
    pagina_contenido = UI["page_container"]
    if pagina == "dashboard":
        crear_dashboard(pagina_contenido)
    elif pagina == "disponibilidad":
        crear_pagina_disponibilidad(pagina_contenido)
    elif pagina == "reserva":
        crear_pagina_reserva(pagina_contenido, numero)
    elif pagina == "buscar":
        crear_pagina_busqueda(pagina_contenido, numero)
    elif pagina == "modificar":
        crear_pagina_modificacion(pagina_contenido, numero)
    elif pagina == "cancelar":
        crear_pagina_cancelacion(pagina_contenido, numero)
    elif pagina == "resumen":
        crear_pagina_resumen(pagina_contenido)
    elif pagina == "informacion":
        crear_pagina_informacion(pagina_contenido)
    actualizar_interfaz()
    UI["page_canvas"].yview_moveto(0)


def ejecutar_consulta_disponibilidad():
    """Abre el módulo visual de disponibilidad de habitaciones."""
    mostrar_pagina("disponibilidad")


def abrir_formulario_reserva(numero=None):
    """Abre el módulo de registro en la misma ventana principal."""
    mostrar_pagina("reserva", numero)


def accion_buscar_habitacion(numero=None):
    """Abre la búsqueda y opcionalmente precarga una habitación."""
    mostrar_pagina("buscar", numero)


def accion_modificar_huesped(numero=None):
    """Abre la edición del huésped y opcionalmente precarga su habitación."""
    mostrar_pagina("modificar", numero)


def accion_cancelar_reserva():
    """Abre el módulo de cancelación con confirmación integrada."""
    mostrar_pagina("cancelar")


def accion_mostrar_resumen():
    """Abre el resumen visual de la operación."""
    mostrar_pagina("resumen")


def salir_interfaz():
    """Confirma el cierre de la aplicación."""
    if messagebox.askyesno(
        "Salir de GRAN HOTEL",
        "¿Deseas cerrar el sistema de reservas?",
        parent=VENTANA,
    ):
        VENTANA.destroy()


def crear_interfaz():
    """Construye la aplicación de escritorio GRAN HOTEL."""
    global VENTANA

    VENTANA = tk.Tk()
    VENTANA.title("GRAN HOTEL | Gestión de reservas")
    VENTANA.geometry("1360x840")
    VENTANA.minsize(1080, 720)
    VENTANA.configure(bg=COLORES["fondo"])
    VENTANA.protocol("WM_DELETE_WINDOW", salir_interfaz)

    estilo = ttk.Style(VENTANA)
    if "clam" in estilo.theme_names():
        estilo.theme_use("clam")
    estilo.configure(
        "TEntry",
        padding=(10, 9),
        fieldbackground=COLORES["blanco"],
        foreground=COLORES["texto"],
        bordercolor=COLORES["borde"],
        lightcolor=COLORES["borde"],
        darkcolor=COLORES["borde"],
    )
    estilo.configure(
        "TCombobox",
        padding=(9, 8),
        fieldbackground=COLORES["blanco"],
        foreground=COLORES["texto"],
        background=COLORES["blanco"],
        bordercolor=COLORES["borde"],
        arrowcolor=COLORES["secundario"],
    )
    estilo.map(
        "TCombobox",
        fieldbackground=[("readonly", COLORES["blanco"])],
        foreground=[("readonly", COLORES["texto"])],
    )

    lateral = tk.Frame(VENTANA, bg=COLORES["navy"], width=246)
    lateral.pack(side="left", fill="y")
    lateral.pack_propagate(False)

    marca = tk.Frame(lateral, bg=COLORES["navy"], padx=21, pady=22)
    marca.pack(fill="x")
    monograma = tk.Label(
        marca,
        text="GH",
        bg=COLORES["navy_claro"],
        fg=COLORES["dorado"],
        font=("Segoe UI", 15, "bold"),
        padx=10,
        pady=8,
    )
    monograma.pack(side="left", padx=(0, 11))
    marca_texto = tk.Frame(marca, bg=COLORES["navy"])
    marca_texto.pack(side="left")
    tk.Label(
        marca_texto,
        text="GRAN HOTEL",
        bg=COLORES["navy"],
        fg="#FFFFFF",
        font=("Segoe UI", 12, "bold"),
    ).pack(anchor="w")
    tk.Label(
        marca_texto,
        text="GESTIÓN DE HOSPEDAJE",
        bg=COLORES["navy"],
        fg="#AAB7C5",
        font=("Segoe UI", 7, "bold"),
    ).pack(anchor="w", pady=(2, 0))

    tk.Label(
        lateral,
        text="OPERACIÓN",
        bg=COLORES["navy"],
        fg="#7D8B9D",
        font=("Segoe UI", 8, "bold"),
        padx=22,
    ).pack(anchor="w", pady=(15, 8))
    menu = tk.Frame(lateral, bg=COLORES["navy"], padx=11)
    menu.pack(fill="x")
    nav_buttons = {}
    for clave, icono, nombre in NAV_ITEMS:
        boton = tk.Button(
            menu,
            text="%s    %s" % (icono, nombre),
            command=lambda destino=clave: mostrar_pagina(destino),
            bg=COLORES["navy"],
            fg="#CBD4DF",
            activebackground=COLORES["navy_claro"],
            activeforeground="#FFFFFF",
            relief="flat",
            bd=0,
            padx=13,
            pady=11,
            anchor="w",
            cursor="hand2",
            font=("Segoe UI", 9),
            highlightthickness=0,
        )
        boton.pack(fill="x", pady=2)
        nav_buttons[clave] = boton

    identidad = tk.Frame(
        lateral,
        bg=COLORES["navy"],
        padx=20,
        pady=16,
        highlightbackground="#29394D",
        highlightthickness=1,
    )
    identidad.pack(side="bottom", fill="x", padx=13, pady=14)
    tk.Label(
        identidad,
        text="PROYECTO ACADÉMICO · 2026",
        bg=COLORES["navy"],
        fg=COLORES["dorado"],
        font=("Segoe UI", 7, "bold"),
    ).pack(anchor="w")
    tk.Label(
        identidad,
        text="Miguel Medina\nUniversidad de Caldas",
        bg=COLORES["navy"],
        fg="#CBD4DF",
        font=("Segoe UI", 8),
        justify="left",
    ).pack(anchor="w", pady=(7, 0))
    crear_boton(
        lateral,
        "↪   Salir",
        salir_interfaz,
        variante="nav",
        anchor="w",
    ).pack(side="bottom", fill="x", padx=12, pady=(0, 8))

    espacio = tk.Frame(VENTANA, bg=COLORES["fondo"])
    espacio.pack(side="left", fill="both", expand=True)
    encabezado = tk.Frame(
        espacio,
        bg=COLORES["blanco"],
        padx=28,
        pady=16,
        highlightbackground=COLORES["borde"],
        highlightthickness=1,
    )
    encabezado.pack(fill="x")
    encabezado_izquierdo = tk.Frame(encabezado, bg=COLORES["blanco"])
    encabezado_izquierdo.pack(side="left", fill="x", expand=True)
    etiqueta_modulo = tk.Label(
        encabezado_izquierdo,
        text="",
        bg=COLORES["blanco"],
        fg=COLORES["texto"],
        font=("Segoe UI", 16, "bold"),
    )
    etiqueta_modulo.pack(anchor="w")
    etiqueta_descripcion = tk.Label(
        encabezado_izquierdo,
        text="",
        bg=COLORES["blanco"],
        fg=COLORES["secundario"],
        font=("Segoe UI", 9),
    )
    etiqueta_descripcion.pack(anchor="w", pady=(3, 0))

    autoria = tk.Frame(encabezado, bg=COLORES["blanco"])
    autoria.pack(side="left", padx=(12, 16))
    tk.Label(
        autoria,
        text="DESARROLLADO POR",
        bg=COLORES["blanco"],
        fg=COLORES["secundario"],
        font=("Segoe UI", 7, "bold"),
    ).pack(anchor="e")
    tk.Label(
        autoria,
        text="Miguel Medina",
        bg=COLORES["blanco"],
        fg=COLORES["texto"],
        font=("Segoe UI", 9, "bold"),
    ).pack(anchor="e", pady=(2, 0))
    crear_boton(
        encabezado,
        "ⓘ  Sistema",
        lambda: mostrar_pagina("informacion"),
        variante="secundario",
    ).pack(side="right")

    feedback = tk.Frame(espacio, bg=COLORES["fondo"])
    feedback_label = tk.Label(
        feedback,
        text="",
        bg=COLORES["azul_claro"],
        fg=COLORES["azul"],
        padx=13,
        pady=11,
        anchor="w",
        font=("Segoe UI", 9, "bold"),
        wraplength=900,
        justify="left",
    )
    feedback_label.pack(fill="x")
    region = tk.Frame(espacio, bg=COLORES["fondo"])
    region.pack(fill="both", expand=True)
    canvas = tk.Canvas(
        region,
        bg=COLORES["fondo"],
        highlightthickness=0,
        borderwidth=0,
    )
    barra = ttk.Scrollbar(region, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=barra.set)
    barra.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)
    page_container = tk.Frame(
        canvas,
        bg=COLORES["fondo"],
        padx=28,
        pady=22,
    )
    ventana_contenido = canvas.create_window(
        (0, 0),
        window=page_container,
        anchor="nw",
    )
    page_container.bind(
        "<Configure>",
        lambda _: canvas.configure(scrollregion=canvas.bbox("all")),
    )
    canvas.bind(
        "<Configure>",
        lambda evento: canvas.itemconfigure(
            ventana_contenido,
            width=evento.width,
        ),
    )
    canvas.bind(
        "<MouseWheel>",
        lambda evento: canvas.yview_scroll(
            int(-evento.delta / 120),
            "units",
        ),
    )

    UI.clear()
    UI.update(
        {
            "nav_buttons": nav_buttons,
            "header_titulo": etiqueta_modulo,
            "header_descripcion": etiqueta_descripcion,
            "feedback": feedback,
            "feedback_label": feedback_label,
            "page_region": region,
            "page_container": page_container,
            "page_canvas": canvas,
        }
    )
    VENTANA.bind("<Escape>", lambda _: salir_interfaz())
    mostrar_pagina("dashboard")
    return VENTANA


def main_terminal():
    """Inicializa el sistema y ejecuta el menú interactivo de la terminal."""
    global HABITACIONES
    HABITACIONES = inicializar_habitaciones()
    print("Sistema de reservas del Gran Hotel")
    consultar_disponibilidad()
    calcular_resumen()

    acciones = {
        "1": consultar_disponibilidad,
        "2": accion_registrar,
        "3": accion_buscar,
        "4": accion_modificar,
        "5": accion_cancelar,
        "6": presentar_resumen_general,
    }

    while True:
        mostrar_menu()
        try:
            opcion = input("Seleccione una opción: ").strip()
            if opcion == "7":
                print("Hasta luego.")
                return
            accion = acciones.get(opcion)
            if accion is None:
                print("Opción no válida. Seleccione un número del 1 al 7.")
            else:
                accion()
        except EOFError:
            print("\nEntrada finalizada. Hasta luego.")
            return


def main():
    """Inicia la interfaz gráfica principal del sistema."""
    global HABITACIONES
    HABITACIONES = inicializar_habitaciones()
    ventana = crear_interfaz()
    ventana.mainloop()


if __name__ == "__main__":
    if "--terminal" in sys.argv[1:]:
        main_terminal()
    else:
        main()
