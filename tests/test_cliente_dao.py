
from unittest.mock import MagicMock, patch
from mysql.connector import Error
from db.cliente_dao import obtener_clientes, insertar_cliente, actualizar_cliente, eliminar_cliente, obtener_mascotas_por_cliente


@patch("db.cliente_dao.obtener_conexion")
def test_obtener_clientes_devuelve_lista(mock_obtener_conexion):

    # 1. Simulamos una conexión a MySQL
    conexion_mock = MagicMock()

    # 2. Simulamos el cursor de esa conexión
    cursor_mock = conexion_mock.cursor.return_value

    # 3. Simulamos los registros que devolvería MySQL
    clientes_esperados = [
        (1, "Juan", "Perez", "3511234567", "juan@gmail.com", "Centro"),
        (2, "Maria", "Lopez", "3517654321", "maria@gmail.com", "Norte")
    ]

    cursor_mock.fetchall.return_value = clientes_esperados

    # 4. Indicamos qué conexión debe devolver la función simulada
    mock_obtener_conexion.return_value = conexion_mock

    # 5. Ejecutamos la función real del DAO
    resultado = obtener_clientes()

    # 6. Comprobamos el resultado
    assert resultado == clientes_esperados

    # 7. Comprobamos que se cerraron los recursos
    cursor_mock.close.assert_called_once()
    conexion_mock.close.assert_called_once()


@patch("db.cliente_dao.obtener_conexion")
def test_obtener_clientes_devuelve_lista_vacia_si_no_hay_conexion(mock_obtener_conexion):

    # Simulamos que no se pudo establecer la conexión
    mock_obtener_conexion.return_value = None

    # Ejecutamos la función real
    resultado = obtener_clientes()

    # Comprobamos que devuelve una lista vacía
    assert resultado == []

    # Comprobamos que intentó obtener una conexión
    mock_obtener_conexion.assert_called_once()


@patch("db.cliente_dao.obtener_conexion")
def test_obtener_clientes_devuelve_lista_vacia_si_hay_error_sql(mock_obtener_conexion):

    conexion_mock = MagicMock()
    cursor_mock = conexion_mock.cursor.return_value

    # Simulamos un error al ejecutar la consulta SQL
    cursor_mock.execute.side_effect = Error("Error simulado de SQL")

    mock_obtener_conexion.return_value = conexion_mock

    resultado = obtener_clientes()

    assert resultado == []

    cursor_mock.close.assert_called_once()
    conexion_mock.close.assert_called_once()
    
@patch("db.cliente_dao.obtener_conexion")
def test_insertar_cliente_correctamente(mock_obtener_conexion):

    conexion_mock = MagicMock()
    cursor_mock = conexion_mock.cursor.return_value

    mock_obtener_conexion.return_value = conexion_mock

    resultado = insertar_cliente(
        "Carlos",
        "Gomez",
        "3511234567",
        "carlos@gmail.com",
        "Centro"
    )

    # Comprobamos que la operación fue exitosa
    assert resultado is True

    # Comprobamos que se confirmó la transacción
    conexion_mock.commit.assert_called_once()

    # Comprobamos que se cerraron los recursos
    cursor_mock.close.assert_called_once()
    conexion_mock.close.assert_called_once()

@patch("db.cliente_dao.obtener_conexion")
def test_insertar_cliente_devuelve_false_si_hay_error(mock_obtener_conexion):

    conexion_mock = MagicMock()
    cursor_mock = conexion_mock.cursor.return_value

    # Simulamos un error al ejecutar el INSERT
    cursor_mock.execute.side_effect = Error("Error simulado de SQL")

    mock_obtener_conexion.return_value = conexion_mock

    resultado = insertar_cliente(
        "Carlos",
        "Gomez",
        "3511234567",
        "carlos@gmail.com",
        "Centro"
    )

    # La función debe informar que la operación falló
    assert resultado is False
    
    # Comprobamos que se revirtió la transacción
    conexion_mock.rollback.assert_called_once()

    # Comprobamos que se cerraron los recursos
    cursor_mock.close.assert_called_once()
    conexion_mock.close.assert_called_once()
    
@patch("db.cliente_dao.obtener_conexion")
def test_actualizar_cliente_correctamente(mock_obtener_conexion):

    conexion_mock = MagicMock()
    cursor_mock = conexion_mock.cursor.return_value

    mock_obtener_conexion.return_value = conexion_mock

    resultado = actualizar_cliente(
        1,
        "Carlos",
        "Gomez",
        "3511234567",
        "carlos@gmail.com",
        "Centro"
    )

    # Comprobamos que la actualización fue exitosa
    assert resultado is True

    # Comprobamos que se confirmó la transacción
    conexion_mock.commit.assert_called_once()

    # Comprobamos que se cerraron los recursos
    cursor_mock.close.assert_called_once()
    conexion_mock.close.assert_called_once()
    
@patch("db.cliente_dao.obtener_conexion")
def test_actualizar_cliente_devuelve_false_si_hay_error(mock_obtener_conexion):

    conexion_mock = MagicMock()
    cursor_mock = conexion_mock.cursor.return_value

    # Simulamos un error durante el UPDATE
    cursor_mock.execute.side_effect = Error("Error simulado de SQL")

    mock_obtener_conexion.return_value = conexion_mock

    resultado = actualizar_cliente(
        1,
        "Carlos",
        "Gomez",
        "3511234567",
        "carlos@gmail.com",
        "Centro"
    )

    # Comprobamos que la función informe el error
    assert resultado is False
    conexion_mock.rollback.assert_called_once()

    # Comprobamos que se cierren los recursos
    cursor_mock.close.assert_called_once()
    conexion_mock.close.assert_called_once()
    
@patch("db.cliente_dao.obtener_conexion")
def test_eliminar_cliente_correctamente(mock_obtener_conexion):

    conexion_mock = MagicMock()
    cursor_mock = conexion_mock.cursor.return_value

    # Simulamos que se eliminó un registro
    cursor_mock.rowcount = 1

    mock_obtener_conexion.return_value = conexion_mock

    resultado = eliminar_cliente(1)

    # Comprobamos que la eliminación fue exitosa
    assert resultado is True

    # Comprobamos que se confirmó la operación
    conexion_mock.commit.assert_called_once()

    # Comprobamos que se cerraron los recursos
    cursor_mock.close.assert_called_once()
    conexion_mock.close.assert_called_once()
    
@patch("db.cliente_dao.obtener_conexion")
def test_eliminar_cliente_devuelve_false_si_no_existe(mock_obtener_conexion):

    conexion_mock = MagicMock()
    cursor_mock = conexion_mock.cursor.return_value

    # Simulamos que no se eliminó ningún registro
    cursor_mock.rowcount = 0

    mock_obtener_conexion.return_value = conexion_mock

    resultado = eliminar_cliente(999)

    # Comprobamos que devuelve False
    assert resultado is False

    # Aunque no se haya eliminado nada, la consulta se confirmó
    conexion_mock.commit.assert_called_once()

    # Comprobamos que se cerraron los recursos
    cursor_mock.close.assert_called_once()
    conexion_mock.close.assert_called_once()
    
@patch("db.cliente_dao.obtener_conexion")
def test_eliminar_cliente_devuelve_false_si_hay_error(mock_obtener_conexion):

    conexion_mock = MagicMock()
    cursor_mock = conexion_mock.cursor.return_value

    # Simulamos un error durante el DELETE
    cursor_mock.execute.side_effect = Error("Error simulado de SQL")

    mock_obtener_conexion.return_value = conexion_mock

    resultado = eliminar_cliente(1)

    # Comprobamos que devuelve False
    assert resultado is False
    conexion_mock.rollback.assert_called_once()

    # Comprobamos que se cerraron los recursos
    cursor_mock.close.assert_called_once()
    conexion_mock.close.assert_called_once()


@patch("db.cliente_dao.obtener_conexion")
def test_obtener_mascotas_por_cliente_devuelve_registros(mock_obtener_conexion):
    conexion_mock = MagicMock()
    cursor_mock = conexion_mock.cursor.return_value
    mascotas_esperadas = [
        (1, "Toby", "Perro"),
        (2, "Michi", "Gato"),
    ]
    cursor_mock.fetchall.return_value = mascotas_esperadas
    mock_obtener_conexion.return_value = conexion_mock

    resultado = obtener_mascotas_por_cliente(5)

    assert resultado == mascotas_esperadas
    cursor_mock.execute.assert_called_once_with(
        """
            SELECT m.id_mascota, m.nombre, e.nombre AS especie
            FROM mascota m
            INNER JOIN especie e ON m.id_especie = e.id_especie
            WHERE m.id_cliente = %s
        """,
        (5,)
    )
    cursor_mock.close.assert_called_once()
    conexion_mock.close.assert_called_once()


@patch("db.cliente_dao.obtener_conexion")
def test_obtener_mascotas_por_cliente_sin_conexion(mock_obtener_conexion):
    mock_obtener_conexion.return_value = None

    assert obtener_mascotas_por_cliente(5) == []


@patch("db.cliente_dao.obtener_conexion")
def test_obtener_mascotas_por_cliente_devuelve_lista_vacia_si_hay_error(mock_obtener_conexion):
    conexion_mock = MagicMock()
    cursor_mock = conexion_mock.cursor.return_value
    cursor_mock.execute.side_effect = Error("Error SQL simulado")
    mock_obtener_conexion.return_value = conexion_mock

    assert obtener_mascotas_por_cliente(5) == []
    cursor_mock.close.assert_called_once()
    conexion_mock.close.assert_called_once()



@patch("db.cliente_dao.obtener_conexion")
def test_insertar_cliente_cierra_conexion_aunque_falle_cierre_cursor(mock_obtener_conexion):
    conexion_mock = MagicMock()
    cursor_mock = conexion_mock.cursor.return_value
    cursor_mock.close.side_effect = Error("Error al cerrar cursor")
    mock_obtener_conexion.return_value = conexion_mock

    resultado = insertar_cliente(
        "Carlos",
        "Gomez",
        "3511234567",
        "carlos@gmail.com",
        "Centro"
    )

    assert resultado is True
    cursor_mock.close.assert_called_once()
    conexion_mock.close.assert_called_once()
