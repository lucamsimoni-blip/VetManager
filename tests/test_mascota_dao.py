from unittest.mock import MagicMock, patch

from mysql.connector import Error

from db.mascota_dao import (
    insertar_mascota,
    obtener_mascotas,
    actualizar_mascota,
    eliminar_mascota,
)


@patch("db.mascota_dao.obtener_conexion")
def test_insertar_mascota_correctamente(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    mock_conexion.return_value = conexion

    resultado = insertar_mascota("Toby", 1, 2)

    assert resultado is True
    cursor.execute.assert_called_once()
    conexion.commit.assert_called_once()
    cursor.close.assert_called_once()
    conexion.close.assert_called_once()


@patch("db.mascota_dao.obtener_conexion")
def test_insertar_mascota_revierte_si_hay_error(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    cursor.execute.side_effect = Error("Error SQL")
    mock_conexion.return_value = conexion

    resultado = insertar_mascota("Toby", 1, 2)

    assert resultado is False
    conexion.rollback.assert_called_once()
    cursor.close.assert_called_once()
    conexion.close.assert_called_once()


@patch("db.mascota_dao.obtener_conexion")
def test_insertar_mascota_sin_conexion(mock_conexion):
    mock_conexion.return_value = None

    assert insertar_mascota("Toby", 1, 2) is False


@patch("db.mascota_dao.obtener_conexion")
def test_obtener_mascotas_devuelve_registros(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    esperadas = [(1, "Toby", "Perro", 2), (2, "Mishi", "Gato", 3)]
    cursor.fetchall.return_value = esperadas
    mock_conexion.return_value = conexion

    resultado = obtener_mascotas()

    assert resultado == esperadas
    cursor.close.assert_called_once()
    conexion.close.assert_called_once()


@patch("db.mascota_dao.obtener_conexion")
def test_obtener_mascotas_sin_conexion(mock_conexion):
    mock_conexion.return_value = None

    assert obtener_mascotas() == []


@patch("db.mascota_dao.obtener_conexion")
def test_obtener_mascotas_devuelve_lista_vacia_si_hay_error(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    cursor.execute.side_effect = Error("Error SQL")
    mock_conexion.return_value = conexion

    assert obtener_mascotas() == []
    cursor.close.assert_called_once()
    conexion.close.assert_called_once()


@patch("db.mascota_dao.obtener_conexion")
def test_actualizar_mascota_correctamente(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    cursor.rowcount = 1
    mock_conexion.return_value = conexion

    resultado = actualizar_mascota(1, "Toby", 2)

    assert resultado is True
    conexion.commit.assert_called_once()
    cursor.close.assert_called_once()
    conexion.close.assert_called_once()


@patch("db.mascota_dao.obtener_conexion")
def test_actualizar_mascota_revierte_si_hay_error(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    cursor.execute.side_effect = Error("Error SQL")
    mock_conexion.return_value = conexion

    resultado = actualizar_mascota(1, "Toby", 2)

    assert resultado is False
    conexion.rollback.assert_called_once()
    cursor.close.assert_called_once()
    conexion.close.assert_called_once()


@patch("db.mascota_dao.obtener_conexion")
def test_eliminar_mascota_correctamente(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    cursor.rowcount = 1
    mock_conexion.return_value = conexion

    resultado = eliminar_mascota(1)

    assert resultado is True
    conexion.commit.assert_called_once()
    cursor.close.assert_called_once()
    conexion.close.assert_called_once()


@patch("db.mascota_dao.obtener_conexion")
def test_eliminar_mascota_devuelve_false_si_no_existe(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    cursor.rowcount = 0
    mock_conexion.return_value = conexion

    resultado = eliminar_mascota(999)

    assert resultado is False
    conexion.commit.assert_called_once()


@patch("db.mascota_dao.obtener_conexion")
def test_eliminar_mascota_revierte_si_hay_error(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    cursor.execute.side_effect = Error("Error SQL")
    mock_conexion.return_value = conexion

    resultado = eliminar_mascota(1)

    assert resultado is False
    conexion.rollback.assert_called_once()
    cursor.close.assert_called_once()
    conexion.close.assert_called_once()
