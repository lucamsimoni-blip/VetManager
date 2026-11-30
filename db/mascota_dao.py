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


def insertar_mascota(nombre, id_especie, id_cliente):
    conn = obtener_conexion()
    if not conn:
        return False

    cursor = None
    try:
        cursor = conn.cursor()
        sql = """
            INSERT INTO mascota (nombre, id_especie, id_cliente)
            VALUES (%s, %s, %s)
        """
        cursor.execute(sql, (nombre, id_especie, id_cliente))
        conn.commit()
        return True
    except mysql.connector.Error as err:
        conn.rollback()
        print(f"Error al insertar mascota: {err}")
        return False
    finally:
        _cerrar_recursos(cursor, conn)


def obtener_mascotas():
    conn = obtener_conexion()
    if not conn:
        return []

    cursor = None
    try:
        cursor = conn.cursor()
        sql = """
            SELECT m.id_mascota, m.nombre, e.nombre AS especie, m.id_cliente
            FROM mascota m
            INNER JOIN especie e ON m.id_especie = e.id_especie
        """
        cursor.execute(sql)
        return cursor.fetchall()
    except mysql.connector.Error as err:
        print(f"Error al obtener mascotas: {err}")
        return []
    finally:
        _cerrar_recursos(cursor, conn)


def obtener_especies():
    conn = obtener_conexion()
    if not conn:
        return []

    cursor = None
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT id_especie, nombre FROM especie")
        return cursor.fetchall()
    except mysql.connector.Error as err:
        print(f"Error al obtener especies: {err}")
        return []
    finally:
        _cerrar_recursos(cursor, conn)


def actualizar_mascota(id_mascota, nombre, id_especie):
    conn = obtener_conexion()
    if not conn:
        return False

    cursor = None
    try:
        cursor = conn.cursor()
        sql = """
            UPDATE mascota
            SET nombre=%s, id_especie=%s
            WHERE id_mascota=%s
        """
        cursor.execute(sql, (nombre, id_especie, id_mascota))
        conn.commit()
        return cursor.rowcount > 0
    except mysql.connector.Error as err:
        conn.rollback()
        print(f"Error al actualizar mascota: {err}")
        return False
    finally:
        _cerrar_recursos(cursor, conn)


def eliminar_mascota(id_mascota):
    conn = obtener_conexion()
    if not conn:
        return False

    cursor = None
    try:
        cursor = conn.cursor()
        sql = "DELETE FROM mascota WHERE id_mascota = %s"
        cursor.execute(sql, (id_mascota,))
        conn.commit()
        return cursor.rowcount > 0
    except mysql.connector.Error as err:
        conn.rollback()
        print(f"Error al eliminar mascota: {err}")
        return False
    finally:
        _cerrar_recursos(cursor, conn)
