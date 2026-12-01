from unittest.mock import MagicMock, patch

from mysql.connector import Error

from db.veterinario_dao import (
    insertar_veterinario,
    obtener_veterinarios,
    actualizar_veterinario,
    eliminar_veterinario,
)


@patch("db.veterinario_dao.obtener_conexion")
def test_insertar_veterinario_correctamente(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    mock_conexion.return_value = conexion

    resultado = insertar_veterinario("Ana", "Lopez", "Clinica")

    assert resultado is True
    conexion.commit.assert_called_once()
    cursor.close.assert_called_once()
    conexion.close.assert_called_once()


@patch("db.veterinario_dao.obtener_conexion")
def test_insertar_veterinario_revierte_si_hay_error(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    cursor.execute.side_effect = Error("Error SQL")
    mock_conexion.return_value = conexion

    resultado = insertar_veterinario("Ana", "Lopez", "Clinica")

    assert resultado is False
    conexion.rollback.assert_called_once()
    cursor.close.assert_called_once()
    conexion.close.assert_called_once()


@patch("db.veterinario_dao.obtener_conexion")
def test_insertar_veterinario_sin_conexion(mock_conexion):
    mock_conexion.return_value = None

    assert insertar_veterinario("Ana", "Lopez", "Clinica") is False


@patch("db.veterinario_dao.obtener_conexion")
def test_obtener_veterinarios_devuelve_registros(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    esperados = [(1, "Ana", "Lopez", "Clinica")]
    cursor.fetchall.return_value = esperados
    mock_conexion.return_value = conexion

    assert obtener_veterinarios() == esperados
    cursor.close.assert_called_once()
    conexion.close.assert_called_once()


@patch("db.veterinario_dao.obtener_conexion")
def test_obtener_veterinarios_sin_conexion(mock_conexion):
    mock_conexion.return_value = None

    assert obtener_veterinarios() == []


@patch("db.veterinario_dao.obtener_conexion")
def test_obtener_veterinarios_devuelve_lista_vacia_si_hay_error(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    cursor.execute.side_effect = Error("Error SQL")
    mock_conexion.return_value = conexion

    assert obtener_veterinarios() == []
    cursor.close.assert_called_once()
    conexion.close.assert_called_once()


@patch("db.veterinario_dao.obtener_conexion")
def test_actualizar_veterinario_correctamente(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    cursor.rowcount = 1
    mock_conexion.return_value = conexion

    resultado = actualizar_veterinario(1, "Ana", "Lopez", "Cirugia")

    assert resultado is True
    conexion.commit.assert_called_once()
    cursor.close.assert_called_once()
    conexion.close.assert_called_once()


@patch("db.veterinario_dao.obtener_conexion")
def test_actualizar_veterinario_devuelve_false_si_no_hay_cambios(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    cursor.rowcount = 0
    mock_conexion.return_value = conexion

    resultado = actualizar_veterinario(1, "Ana", "Lopez", "Cirugia")

    assert resultado is False
    conexion.commit.assert_called_once()


@patch("db.veterinario_dao.obtener_conexion")
def test_actualizar_veterinario_revierte_si_hay_error(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    cursor.execute.side_effect = Error("Error SQL")
    mock_conexion.return_value = conexion

    resultado = actualizar_veterinario(1, "Ana", "Lopez", "Cirugia")

    assert resultado is False
    conexion.rollback.assert_called_once()
    cursor.close.assert_called_once()
    conexion.close.assert_called_once()


@patch("db.veterinario_dao.obtener_conexion")
def test_eliminar_veterinario_correctamente(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    cursor.rowcount = 1
    mock_conexion.return_value = conexion

    resultado = eliminar_veterinario(1)

    assert resultado is True
    conexion.commit.assert_called_once()
    cursor.close.assert_called_once()
    conexion.close.assert_called_once()


@patch("db.veterinario_dao.obtener_conexion")
def test_eliminar_veterinario_devuelve_false_si_no_existe(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    cursor.rowcount = 0
    mock_conexion.return_value = conexion

    resultado = eliminar_veterinario(999)

    assert resultado is False
    conexion.commit.assert_called_once()


@patch("db.veterinario_dao.obtener_conexion")
def test_eliminar_veterinario_revierte_si_hay_error(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    cursor.execute.side_effect = Error("Error SQL")
    mock_conexion.return_value = conexion

    resultado = eliminar_veterinario(1)

    assert resultado is False
    conexion.rollback.assert_called_once()
    cursor.close.assert_called_once()
    conexion.close.assert_called_once()
