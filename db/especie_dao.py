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


def obtener_especies():
    conn = obtener_conexion()
    if not conn:
        return []

    cursor = None
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id_especie, nombre FROM especie ORDER BY nombre ASC"
        )
        return cursor.fetchall()
    except mysql.connector.Error as err:
        print(f"Error al obtener especies: {err}")
        return []
    finally:
        _cerrar_recursos(cursor, conn)
