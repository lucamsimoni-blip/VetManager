from unittest.mock import MagicMock, patch

from mysql.connector import Error

from db.turno_dao import (
    verificar_disponibilidad_turno,
    insertar_turno,
    obtener_veterinarios,
    obtener_reporte_turnos,
    obtener_turno_por_id,
    actualizar_turno,
    eliminar_turno,
    buscar_turnos,
)


@patch("db.turno_dao.obtener_conexion")
def test_verificar_disponibilidad_turno_libre(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    cursor.fetchall.return_value = []
    mock_conexion.return_value = conexion

    disponible, mensaje = verificar_disponibilidad_turno(
        "2026-12-10", "10:00", 1, 2
    )

    assert disponible is True
    assert mensaje == ""
    cursor.close.assert_called_once()
    conexion.close.assert_called_once()


@patch("db.turno_dao.obtener_conexion")
def test_verificar_disponibilidad_rechaza_veterinario_ocupado(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    cursor.fetchall.return_value = [(1, 99)]
    mock_conexion.return_value = conexion

    disponible, mensaje = verificar_disponibilidad_turno(
        "2026-12-10", "10:00", 1, 2
    )

    assert disponible is False
    assert "veterinario" in mensaje.lower()


@patch("db.turno_dao.obtener_conexion")
def test_verificar_disponibilidad_rechaza_mascota_ocupada(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    cursor.fetchall.return_value = [(99, 2)]
    mock_conexion.return_value = conexion

    disponible, mensaje = verificar_disponibilidad_turno(
        "2026-12-10", "10:00", 1, 2
    )

    assert disponible is False
    assert "mascota" in mensaje.lower()


@patch("db.turno_dao.obtener_conexion")
def test_verificar_disponibilidad_ignora_turno_que_se_esta_editando(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    cursor.fetchall.return_value = []
    mock_conexion.return_value = conexion

    disponible, mensaje = verificar_disponibilidad_turno(
        "2026-12-10", "10:00", 1, 2, id_turno=7
    )

    assert disponible is True
    parametros = cursor.execute.call_args.args[1]
    assert parametros == ("2026-12-10", "10:00", 7)


@patch("db.turno_dao.obtener_conexion")
def test_verificar_disponibilidad_turno_cancelado_no_consulta_bd(mock_conexion):
    disponible, mensaje = verificar_disponibilidad_turno(
        "2026-12-10", "10:00", 1, 2, estado="Cancelado"
    )

    assert disponible is True
    assert mensaje == ""
    mock_conexion.assert_not_called()


@patch("db.turno_dao.obtener_conexion")
def test_verificar_disponibilidad_devuelve_error_si_no_hay_conexion(mock_conexion):
    mock_conexion.return_value = None

    disponible, mensaje = verificar_disponibilidad_turno(
        "2026-12-10", "10:00", 1, 2
    )

    assert disponible is False
    assert "conectar" in mensaje.lower()


@patch("db.turno_dao.obtener_conexion")
def test_verificar_disponibilidad_devuelve_error_si_falla_sql(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    cursor.execute.side_effect = Error("Error SQL")
    mock_conexion.return_value = conexion

    disponible, mensaje = verificar_disponibilidad_turno(
        "2026-12-10", "10:00", 1, 2
    )

    assert disponible is False
    assert "verificar" in mensaje.lower()
    cursor.close.assert_called_once()
    conexion.close.assert_called_once()


@patch("db.turno_dao.obtener_conexion")
def test_insertar_turno_correctamente(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    mock_conexion.return_value = conexion

    resultado = insertar_turno(
        "2026-12-10", "10:00", "Control", "Pendiente", 1, 2
    )

    assert resultado is True
    conexion.commit.assert_called_once()
    cursor.close.assert_called_once()
    conexion.close.assert_called_once()


@patch("db.turno_dao.obtener_conexion")
def test_insertar_turno_revierte_si_hay_error(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    cursor.execute.side_effect = Error("Error SQL")
    mock_conexion.return_value = conexion

    resultado = insertar_turno(
        "2026-12-10", "10:00", "Control", "Pendiente", 1, 2
    )

    assert resultado is False
    conexion.rollback.assert_called_once()
    cursor.close.assert_called_once()
    conexion.close.assert_called_once()


@patch("db.turno_dao.obtener_conexion")
def test_insertar_turno_sin_conexion(mock_conexion):
    mock_conexion.return_value = None

    assert insertar_turno(
        "2026-12-10", "10:00", "Control", "Pendiente", 1, 2
    ) is False


@patch("db.turno_dao.obtener_conexion")
def test_obtener_veterinarios_devuelve_registros(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    esperados = [(1, "Ana", "Lopez")]
    cursor.fetchall.return_value = esperados
    mock_conexion.return_value = conexion

    assert obtener_veterinarios() == esperados
    cursor.close.assert_called_once()
    conexion.close.assert_called_once()


@patch("db.turno_dao.obtener_conexion")
def test_obtener_veterinarios_sin_conexion(mock_conexion):
    mock_conexion.return_value = None

    assert obtener_veterinarios() == []


@patch("db.turno_dao.obtener_conexion")
def test_obtener_veterinarios_devuelve_lista_vacia_si_hay_error(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    cursor.execute.side_effect = Error("Error SQL")
    mock_conexion.return_value = conexion

    assert obtener_veterinarios() == []
    cursor.close.assert_called_once()
    conexion.close.assert_called_once()


@patch("db.turno_dao.obtener_conexion")
def test_obtener_reporte_turnos_devuelve_registros(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    esperados = [(1, "2026-12-10", "10:00", "Toby", "Juan Perez",
                  "Ana Lopez", "Control", "Pendiente")]
    cursor.fetchall.return_value = esperados
    mock_conexion.return_value = conexion

    assert obtener_reporte_turnos() == esperados
    cursor.close.assert_called_once()
    conexion.close.assert_called_once()


@patch("db.turno_dao.obtener_conexion")
def test_obtener_reporte_turnos_sin_conexion(mock_conexion):
    mock_conexion.return_value = None

    assert obtener_reporte_turnos() == []


@patch("db.turno_dao.obtener_conexion")
def test_obtener_reporte_turnos_devuelve_lista_vacia_si_hay_error(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    cursor.execute.side_effect = Error("Error SQL")
    mock_conexion.return_value = conexion

    assert obtener_reporte_turnos() == []
    cursor.close.assert_called_once()
    conexion.close.assert_called_once()


@patch("db.turno_dao.obtener_conexion")
def test_actualizar_turno_correctamente(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    mock_conexion.return_value = conexion

    resultado = actualizar_turno(
        7, "2026-12-10", "10:00", "Control", "Pendiente", 1, 2
    )

    assert resultado is True
    conexion.commit.assert_called_once()
    cursor.close.assert_called_once()
    conexion.close.assert_called_once()


@patch("db.turno_dao.obtener_conexion")
def test_actualizar_turno_revierte_si_hay_error(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    cursor.execute.side_effect = Error("Error SQL")
    mock_conexion.return_value = conexion

    resultado = actualizar_turno(
        7, "2026-12-10", "10:00", "Control", "Pendiente", 1, 2
    )

    assert resultado is False
    conexion.rollback.assert_called_once()
    cursor.close.assert_called_once()
    conexion.close.assert_called_once()


@patch("db.turno_dao.obtener_conexion")
def test_actualizar_turno_sin_conexion(mock_conexion):
    mock_conexion.return_value = None

    assert actualizar_turno(
        7, "2026-12-10", "10:00", "Control", "Pendiente", 1, 2
    ) is False


@patch("db.turno_dao.obtener_conexion")
def test_eliminar_turno_correctamente(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    mock_conexion.return_value = conexion

    assert eliminar_turno(7) is True
    conexion.commit.assert_called_once()
    cursor.close.assert_called_once()
    conexion.close.assert_called_once()


@patch("db.turno_dao.obtener_conexion")
def test_eliminar_turno_revierte_si_hay_error(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    cursor.execute.side_effect = Error("Error SQL")
    mock_conexion.return_value = conexion

    assert eliminar_turno(7) is False
    conexion.rollback.assert_called_once()
    cursor.close.assert_called_once()
    conexion.close.assert_called_once()


@patch("db.turno_dao.obtener_conexion")
def test_eliminar_turno_sin_conexion(mock_conexion):
    mock_conexion.return_value = None

    assert eliminar_turno(7) is False


@patch("db.turno_dao.obtener_conexion")
def test_buscar_turnos_devuelve_resultados(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    esperados = [(1, "2026-12-10", "10:00", "Toby", "Juan Perez",
                  "Ana Lopez", "Control", "Pendiente")]
    cursor.fetchall.return_value = esperados
    mock_conexion.return_value = conexion

    assert buscar_turnos("Toby") == esperados
    parametros = cursor.execute.call_args.args[1]
    assert len(parametros) == 12
    assert set(parametros) == {"%toby%"}
    cursor.close.assert_called_once()
    conexion.close.assert_called_once()


@patch("db.turno_dao.obtener_conexion")
def test_buscar_turnos_normaliza_espacios_y_busca_todos_los_terminos(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    cursor.fetchall.return_value = []
    mock_conexion.return_value = conexion

    assert buscar_turnos("  Juan   Perez  ") == []
    parametros = cursor.execute.call_args.args[1]

    assert len(parametros) == 24
    assert parametros[:12] == ("%juan%",) * 12
    assert parametros[12:] == ("%perez%",) * 12
    consulta = cursor.execute.call_args.args[0]
    assert consulta.count(" AND ") >= 1
    assert "t.motivo" in consulta
    assert "v.apellido" in consulta
    assert "t.fecha" in consulta
    assert "t.hora" in consulta


@patch("db.turno_dao.obtener_conexion")
def test_buscar_turnos_criterio_vacio_no_consulta_bd(mock_conexion):
    assert buscar_turnos("   ") == []
    mock_conexion.assert_not_called()


@patch("db.turno_dao.obtener_conexion")
def test_buscar_turnos_sin_conexion(mock_conexion):
    mock_conexion.return_value = None

    assert buscar_turnos("Toby") == []


@patch("db.turno_dao.obtener_conexion")
def test_buscar_turnos_devuelve_lista_vacia_si_hay_error(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    cursor.execute.side_effect = Error("Error SQL")
    mock_conexion.return_value = conexion

    assert buscar_turnos("Toby") == []
    cursor.close.assert_called_once()
    conexion.close.assert_called_once()



@patch("db.turno_dao.obtener_conexion")
def test_obtener_veterinarios_cierra_conexion_aunque_falle_cierre_cursor(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    cursor.fetchall.return_value = [(1, "Ana", "Lopez")]
    cursor.close.side_effect = Error("Error al cerrar cursor")
    mock_conexion.return_value = conexion

    resultado = obtener_veterinarios()

    assert resultado == [(1, "Ana", "Lopez")]
    cursor.close.assert_called_once()
    conexion.close.assert_called_once()

@patch("db.turno_dao.obtener_conexion")
def test_obtener_turno_por_id_devuelve_datos_con_ids(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    esperado = (7, "2026-12-10", "10:00", 22, 5, "Control", "Pendiente")
    cursor.fetchone.return_value = esperado
    mock_conexion.return_value = conexion

    resultado = obtener_turno_por_id(7)

    assert resultado == esperado
    cursor.execute.assert_called_once()
    assert cursor.execute.call_args.args[1] == (7,)
    cursor.close.assert_called_once()
    conexion.close.assert_called_once()


@patch("db.turno_dao.obtener_conexion")
def test_obtener_turno_por_id_sin_conexion(mock_conexion):
    mock_conexion.return_value = None

    assert obtener_turno_por_id(7) is None


@patch("db.turno_dao.obtener_conexion")
def test_obtener_turno_por_id_devuelve_none_si_hay_error(mock_conexion):
    conexion = MagicMock()
    cursor = conexion.cursor.return_value
    cursor.execute.side_effect = Error("Error SQL")
    mock_conexion.return_value = conexion

    assert obtener_turno_por_id(7) is None
    cursor.close.assert_called_once()
    conexion.close.assert_called_once()

