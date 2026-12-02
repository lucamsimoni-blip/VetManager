import mysql.connector
from db.conexion import obtener_conexion


def _cerrar_recursos(cursor, conn):
    """Cierra cursor y conexión sin interrumpir el manejo de errores."""
    if cursor is not None:
        try:
            cursor.close()
        except mysql.connector.Error:
            pass

    if conn is not None:
        try:
            conn.close()
        except mysql.connector.Error:
            pass


def verificar_disponibilidad_turno(fecha, hora, id_veterinario, id_mascota,
                                    id_turno=None, estado="Pendiente"):
    """
    Comprueba que no exista otro turno activo para el mismo veterinario
    o la misma mascota en la misma fecha y hora.
    Los turnos cancelados no bloquean el horario.
    """
    if estado == "Cancelado":
        return True, ""

    conn = obtener_conexion()
    if not conn:
        return False, "No se pudo conectar con la base de datos."

    cursor = None
    try:
        cursor = conn.cursor()
        query = """
            SELECT id_veterinario, id_mascota
            FROM turno
            WHERE fecha = %s
              AND hora = %s
              AND estado <> 'Cancelado'
        """
        parametros = [fecha, hora]

        if id_turno is not None:
            query += " AND id_turno <> %s"
            parametros.append(id_turno)

        cursor.execute(query, tuple(parametros))
        turnos = cursor.fetchall()

        for vet_existente, mascota_existente in turnos:
            if vet_existente == id_veterinario:
                return False, "El veterinario seleccionado ya tiene un turno activo en esa fecha y hora."
            if mascota_existente == id_mascota:
                return False, "La mascota seleccionada ya tiene un turno activo en esa fecha y hora."

        return True, ""
    except mysql.connector.Error as err:
        print(f"Error al verificar disponibilidad del turno: {err}")
        return False, "No se pudo verificar la disponibilidad del horario."
    finally:
        _cerrar_recursos(cursor, conn)


def insertar_turno(fecha, hora, motivo, estado, id_veterinario, id_mascota):
    conn = obtener_conexion()
    if not conn:
        return False

    cursor = None
    try:
        cursor = conn.cursor()
        query = """
            INSERT INTO turno (fecha, hora, motivo, estado, id_veterinario, id_mascota)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        cursor.execute(query, (fecha, hora, motivo, estado, id_veterinario, id_mascota))
        conn.commit()
        return True
    except mysql.connector.Error as err:
        conn.rollback()
        print(f"Error al insertar turno: {err}")
        return False
    finally:
        _cerrar_recursos(cursor, conn)


def obtener_veterinarios():
    conn = obtener_conexion()
    if not conn:
        return []

    cursor = None
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT id_veterinario, nombre, apellido FROM veterinario")
        return cursor.fetchall()
    except mysql.connector.Error as err:
        print(f"Error al obtener veterinarios: {err}")
        return []
    finally:
        _cerrar_recursos(cursor, conn)


def obtener_reporte_turnos():
    conn = obtener_conexion()
    if not conn:
        return []

    cursor = None
    try:
        cursor = conn.cursor()
        query = """
            SELECT
                t.id_turno,
                t.fecha,
                TIME_FORMAT(t.hora, '%H:%i') AS hora,
                m.nombre AS mascota,
                CONCAT(c.nombre, ' ', c.apellido) AS cliente,
                CONCAT(v.nombre, ' ', v.apellido) AS veterinario,
                t.motivo,
                t.estado
            FROM turno t
            JOIN mascota m ON t.id_mascota = m.id_mascota
            JOIN cliente c ON m.id_cliente = c.id_cliente
            JOIN veterinario v ON t.id_veterinario = v.id_veterinario
            ORDER BY t.fecha ASC, t.hora ASC
        """
        cursor.execute(query)
        return cursor.fetchall()
    except mysql.connector.Error as err:
        print(f"Error al obtener el reporte de turnos: {err}")
        return []
    finally:
        _cerrar_recursos(cursor, conn)


def obtener_turno_por_id(id_turno):
    """Obtiene los datos de un turno usando sus identificadores relacionados."""
    conn = obtener_conexion()
    if not conn:
        return None

    cursor = None
    try:
        cursor = conn.cursor()
        query = """
            SELECT
                id_turno,
                fecha,
                TIME_FORMAT(hora, '%H:%i') AS hora,
                id_mascota,
                id_veterinario,
                motivo,
                estado
            FROM turno
            WHERE id_turno = %s
        """
        cursor.execute(query, (id_turno,))
        return cursor.fetchone()
    except mysql.connector.Error as err:
        print(f"Error al obtener el turno: {err}")
        return None
    finally:
        _cerrar_recursos(cursor, conn)


def actualizar_turno(id_turno, fecha, hora, motivo, estado, id_veterinario, id_mascota):
    conn = obtener_conexion()
    if not conn:
        return False

    cursor = None
    try:
        cursor = conn.cursor()
        sql = """
            UPDATE turno
            SET fecha=%s, hora=%s, motivo=%s, estado=%s,
                id_veterinario=%s, id_mascota=%s
            WHERE id_turno=%s
        """
        cursor.execute(
            sql,
            (fecha, hora, motivo, estado, id_veterinario, id_mascota, id_turno)
        )
        conn.commit()
        return True
    except mysql.connector.Error as err:
        conn.rollback()
        print(f"Error al actualizar turno: {err}")
        return False
    finally:
        _cerrar_recursos(cursor, conn)


def eliminar_turno(id_turno):
    conn = obtener_conexion()
    if not conn:
        return False

    cursor = None
    try:
        cursor = conn.cursor()
        sql = "DELETE FROM turno WHERE id_turno = %s"
        cursor.execute(sql, (id_turno,))
        conn.commit()
        return True
    except mysql.connector.Error as err:
        conn.rollback()
        print(f"Error al eliminar turno: {err}")
        return False
    finally:
        _cerrar_recursos(cursor, conn)


def buscar_turnos(criterio):
    """
    Busca turnos por uno o varios términos.

    Cada término debe aparecer en alguno de los campos buscables.
    Se normalizan los espacios para evitar fallos por espacios repetidos
    o al principio/final del texto.
    """
    criterio_normalizado = " ".join(str(criterio or "").split())
    if not criterio_normalizado:
        return []

    conn = obtener_conexion()
    if not conn:
        return []

    cursor = None
    try:
        cursor = conn.cursor()

        campos_buscables = (
            "CAST(t.id_turno AS CHAR)",
            "CAST(t.fecha AS CHAR)",
            "TIME_FORMAT(t.hora, '%H:%i')",
            "m.nombre",
            "c.nombre",
            "c.apellido",
            "CONCAT_WS(' ', c.nombre, c.apellido)",
            "v.nombre",
            "v.apellido",
            "CONCAT_WS(' ', v.nombre, v.apellido)",
            "t.motivo",
            "t.estado",
        )

        # Se genera un grupo OR por término y se unen los grupos con AND.
        # Así, "Juan Perez" encuentra al cliente aunque sean dos columnas.
        terminos = criterio_normalizado.split()
        condiciones = []
        parametros = []

        for termino in terminos:
            coincidencias = [
                "LOWER(COALESCE(" + campo + ", '')) LIKE %s"
                for campo in campos_buscables
            ]
            condiciones.append("(" + " OR ".join(coincidencias) + ")")
            valor = f"%{termino.lower()}%"
            parametros.extend([valor] * len(campos_buscables))

        query = """
            SELECT
                t.id_turno,
                t.fecha,
                TIME_FORMAT(t.hora, '%H:%i') AS hora,
                m.nombre AS mascota,
                CONCAT(c.nombre, ' ', c.apellido) AS cliente,
                CONCAT(v.nombre, ' ', v.apellido) AS veterinario,
                t.motivo,
                t.estado
            FROM turno t
            JOIN mascota m ON t.id_mascota = m.id_mascota
            JOIN cliente c ON m.id_cliente = c.id_cliente
            JOIN veterinario v ON t.id_veterinario = v.id_veterinario
            WHERE """ + " AND ".join(condiciones) + """
            ORDER BY t.fecha ASC, t.hora ASC
        """

        cursor.execute(query, tuple(parametros))
        return cursor.fetchall()
    except mysql.connector.Error as err:
        print(f"Error al buscar turnos: {err}")
        return []
    finally:
        _cerrar_recursos(cursor, conn)
