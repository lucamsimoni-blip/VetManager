import mysql.connector
from db.conexion import obtener_conexion


def _cerrar_recursos(cursor, conn):
    """Cierra cursor y conexión, incluso si la operación falla."""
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


def insertar_veterinario(nombre, apellido, especialidad):
    conn = obtener_conexion()
    if not conn:
        return False

    cursor = None
    try:
        cursor = conn.cursor()
        query = """
            INSERT INTO veterinario (nombre, apellido, especialidad)
            VALUES (%s, %s, %s)
        """
        cursor.execute(query, (nombre, apellido, especialidad))
        conn.commit()
        return True
    except mysql.connector.Error as err:
        conn.rollback()
        print(f"Error al insertar veterinario: {err}")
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
        query = """
            SELECT id_veterinario, nombre, apellido, especialidad
            FROM veterinario
        """
        cursor.execute(query)
        return cursor.fetchall()
    except mysql.connector.Error as err:
        print(f"Error al obtener veterinarios: {err}")
        return []
    finally:
        _cerrar_recursos(cursor, conn)


def actualizar_veterinario(id_veterinario, nombre, apellido, especialidad):
    conn = obtener_conexion()
    if not conn:
        return False

    cursor = None
    try:
        cursor = conn.cursor()
        query = """
            UPDATE veterinario
            SET nombre=%s, apellido=%s, especialidad=%s
            WHERE id_veterinario=%s
        """
        cursor.execute(
            query, (nombre, apellido, especialidad, id_veterinario)
        )
        conn.commit()
        return cursor.rowcount > 0
    except mysql.connector.Error as err:
        conn.rollback()
        print(f"Error al actualizar veterinario: {err}")
        return False
    finally:
        _cerrar_recursos(cursor, conn)


def eliminar_veterinario(id_veterinario):
    conn = obtener_conexion()
    if not conn:
        return False

    cursor = None
    try:
        cursor = conn.cursor()
        query = "DELETE FROM veterinario WHERE id_veterinario = %s"
        cursor.execute(query, (id_veterinario,))
        conn.commit()
        return cursor.rowcount > 0
    except mysql.connector.Error as err:
        conn.rollback()
        print(f"Error al eliminar veterinario: {err}")
        return False
    finally:
        _cerrar_recursos(cursor, conn)
