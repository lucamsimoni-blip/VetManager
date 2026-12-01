from unittest.mock import MagicMock, patch

from mysql.connector import Error

from db.especie_dao import obtener_especies


@patch("db.especie_dao.obtener_conexion")
def test_obtener_especies_devuelve_lista(mock_obtener_conexion):
    conexion_mock = MagicMock()
    cursor_mock = conexion_mock.cursor.return_value

    especies_esperadas = [
        (2, "Gato"),
        (1, "Perro"),
        (3, "Ave"),
    ]
    cursor_mock.fetchall.return_value = especies_esperadas
    mock_obtener_conexion.return_value = conexion_mock

    resultado = obtener_especies()

    assert resultado == especies_esperadas
    cursor_mock.execute.assert_called_once()
    cursor_mock.close.assert_called_once()
    conexion_mock.close.assert_called_once()


@patch("db.especie_dao.obtener_conexion")
def test_obtener_especies_devuelve_lista_vacia_si_no_hay_conexion(
    mock_obtener_conexion,
):
    mock_obtener_conexion.return_value = None

    resultado = obtener_especies()

    assert resultado == []
    mock_obtener_conexion.assert_called_once()


@patch("db.especie_dao.obtener_conexion")
def test_obtener_especies_devuelve_lista_vacia_si_hay_error_sql(
    mock_obtener_conexion,
):
    conexion_mock = MagicMock()
    cursor_mock = conexion_mock.cursor.return_value
    cursor_mock.execute.side_effect = Error("Error simulado de SQL")
    mock_obtener_conexion.return_value = conexion_mock

    resultado = obtener_especies()

    assert resultado == []
    cursor_mock.close.assert_called_once()
    conexion_mock.close.assert_called_once()
