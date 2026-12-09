"""Sistema de reservas del Gran Hotel para ejecutar desde la terminal."""

#
HABITACIONES = {}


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
        "=== ESTADO ANTES DE CANCELAR: ===\n%s\n\n"
        "=== RESERVA CANCELADA\n ==="
        "=== ESTADO DESPUÉS DE CANCELAR: ===\n%s"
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


def main():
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


if __name__ == "__main__":
    main()
