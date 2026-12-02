from datetime import date, timedelta

import pytest

from utils.validaciones import (
    validar_campo_vacio, validar_solo_fecha, validar_solo_hora,
    validar_fecha, validar_hora, validar_telefono, validar_email,
)


@pytest.mark.parametrize('texto', ['', '   ', '\t', '\n'])
def test_validar_campo_vacio_rechaza_valores_vacios(texto):
    valido, mensaje = validar_campo_vacio(texto, 'Nombre')
    assert valido is False
    assert 'Nombre' in mensaje


def test_validar_campo_vacio_acepta_texto():
    assert validar_campo_vacio('Luna', 'Nombre') == (True, '')


@pytest.mark.parametrize('texto', ['', '2026-11-30', '12-05'])
def test_validar_solo_fecha_acepta_digitos_y_guiones(texto):
    assert validar_solo_fecha(texto) is True


@pytest.mark.parametrize('texto', ['30/11/2026', '2026a11', '2026 11 30'])
def test_validar_solo_fecha_rechaza_caracteres_no_permitidos(texto):
    assert validar_solo_fecha(texto) is False


@pytest.mark.parametrize('texto', ['', '08:00', '1830', '12:'])
def test_validar_solo_hora_acepta_digitos_y_dos_puntos(texto):
    assert validar_solo_hora(texto) is True


@pytest.mark.parametrize('texto', ['8.30', '12h30', '12 30'])
def test_validar_solo_hora_rechaza_caracteres_no_permitidos(texto):
    assert validar_solo_hora(texto) is False


def test_validar_fecha_acepta_fecha_actual():
    assert validar_fecha(date.today().strftime('%Y-%m-%d')) == (True, '')


def test_validar_fecha_rechaza_fecha_pasada():
    fecha = (date.today() - timedelta(days=1)).strftime('%Y-%m-%d')
    valido, mensaje = validar_fecha(fecha)
    assert valido is False
    assert 'anteriores' in mensaje


def test_validar_fecha_permite_fecha_pasada_al_editar():
    fecha = (date.today() - timedelta(days=1)).strftime('%Y-%m-%d')
    assert validar_fecha(fecha, permitir_pasada=True) == (True, '')


def test_validar_fecha_edicion_sigue_rechazando_formato_invalido():
    valido, mensaje = validar_fecha('2026-02-30', permitir_pasada=True)
    assert valido is False
    assert 'válida' in mensaje


@pytest.mark.parametrize('texto', ['2026-02-30', '30/11/2026', '2026-1-2', ''])
def test_validar_fecha_rechaza_fecha_invalida_o_formato_incorrecto(texto):
    valido, mensaje = validar_fecha(texto)
    assert valido is False
    assert mensaje


@pytest.mark.parametrize('hora', ['08:00', '08:30', '12:00', '18:30'])
def test_validar_hora_acepta_horarios_validos(hora):
    assert validar_hora(hora) == (True, '')


@pytest.mark.parametrize('hora', ['07:30', '19:00', '12:15', '12:45', '8:00', '25:00', ''])
def test_validar_hora_rechaza_horarios_invalidos(hora):
    valido, mensaje = validar_hora(hora)
    assert valido is False
    assert mensaje


@pytest.mark.parametrize('telefono', ['3511234567', '1234567'])
def test_validar_telefono_acepta_minimo_siete_digitos(telefono):
    assert validar_telefono(telefono) == (True, '')


@pytest.mark.parametrize('telefono', ['123456', '351-1234567', 'abc123456', ''])
def test_validar_telefono_rechaza_entradas_invalidas(telefono):
    valido, mensaje = validar_telefono(telefono)
    assert valido is False
    assert mensaje


@pytest.mark.parametrize('email', ['usuario@example.com', 'nombre.apellido@dominio.com'])
def test_validar_email_acepta_correos_validos(email):
    assert validar_email(email) == (True, '')


@pytest.mark.parametrize('email', ['usuario@', 'usuario.com', 'usuario@dominio', 'correo con espacios@example.com'])
def test_validar_email_rechaza_correos_invalidos(email):
    valido, mensaje = validar_email(email)
    assert valido is False
    assert mensaje


def test_validar_email_permite_campo_opcional_vacio():
    assert validar_email('') == (True, '')
    assert validar_email('   ') == (True, '')
