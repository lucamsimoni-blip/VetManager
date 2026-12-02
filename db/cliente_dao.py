import mysql.connector
from db.conexion import obtener_conexion


def _cerrar_recursos(cursor, conn):
    """Cierra cursor y conexión aunque falle el cierre del cursor."""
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



def insertar_cliente(nombre, apellido, telefono, email="", direccion=""):
    conn = obtener_conexion()
    if not conn:
        return False

    cursor = None
    try:
        cursor = conn.cursor()
        sql = """
            INSERT INTO cliente (nombre, apellido, telefono, email, direccion)
            VALUES (%s, %s, %s, %s, %s)
        """
        cursor.execute(sql, (nombre, apellido, telefono, email, direccion))
        conn.commit()
        return True
    except mysql.connector.Error as err:
        print(f"Error al insertar cliente: {err}")
        
        if conn:
            conn.rollback()  # Revertir la transacción en caso de error
        return False
    finally:
        _cerrar_recursos(cursor, conn)


def obtener_clientes():
    conn = obtener_conexion()
    if not conn:
        return []

    cursor = None
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT id_cliente, nombre, apellido, telefono, email, direccion
            FROM cliente
            ORDER BY id_cliente DESC
            """
        )
        return cursor.fetchall()
    except mysql.connector.Error as err:
        print(f"Error al obtener clientes: {err}")
        return []
    finally:
        _cerrar_recursos(cursor, conn)


def obtener_mascotas_por_cliente(id_cliente):
    conn = obtener_conexion()
    if not conn:
        return []

    cursor = None
    try:
        cursor = conn.cursor()
        sql = """
            SELECT m.id_mascota, m.nombre, e.nombre AS especie
            FROM mascota m
            INNER JOIN especie e ON m.id_especie = e.id_especie
            WHERE m.id_cliente = %s
        """
        cursor.execute(sql, (id_cliente,))
        return cursor.fetchall()
    except mysql.connector.Error as err:
        print(f"Error al obtener mascotas del cliente: {err}")
        return []
    finally:
        _cerrar_recursos(cursor, conn)


def actualizar_cliente(id_cliente, nombre, apellido, telefono, email, direccion=""):
    conn = obtener_conexion()
    if not conn:
        return False

    cursor = None
    try:
        cursor = conn.cursor()
        sql = """
            UPDATE cliente
            SET nombre=%s, apellido=%s, telefono=%s, email=%s, direccion=%s
            WHERE id_cliente=%s
        """
        cursor.execute(
            sql,
            (nombre, apellido, telefono, email, direccion, id_cliente)
        )
        conn.commit()
        return True
    except mysql.connector.Error as err:
        print(f"Error al actualizar cliente: {err}")
        
        if conn:
            conn.rollback()  # Revertir la transacción en caso de error
        return False
    finally:
        _cerrar_recursos(cursor, conn)


def eliminar_cliente(id_cliente):
    conn = obtener_conexion()
    if not conn:
        return False

    cursor = None
    try:
        cursor = conn.cursor()
        sql = "DELETE FROM cliente WHERE id_cliente = %s"
        cursor.execute(sql, (id_cliente,))
        conn.commit()
        return cursor.rowcount > 0
    except mysql.connector.Error as err:
        print(f"Error al eliminar cliente: {err}")
        
        if conn:
            conn.rollback()  # Revertir la transacción en caso de error
        return False
    finally:
        _cerrar_recursos(cursor, conn)
