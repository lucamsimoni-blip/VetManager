-- =========================================================
-- DATOS DE PRUEBA PARA VETMANAGER
-- Ejecutar sobre una base ya creada: USE vet_manager;
-- No elimina ni modifica registros existentes.
-- Es repetible: evita volver a insertar los mismos datos.
-- =========================================================

USE vet_manager;
START TRANSACTION;

-- 1. Clientes ficticios. El teléfono identifica cada registro de prueba.
INSERT INTO cliente (nombre, apellido, telefono, email, direccion)
SELECT datos.nombre, datos.apellido, datos.telefono, datos.email, datos.direccion
FROM (
    SELECT 'Camila' nombre, 'Torres' apellido, '3547001001' telefono, 'camila.torres@example.com' email, 'Belgrano 120' direccion
    UNION ALL SELECT 'Matías', 'Herrera', '3547001002', 'matias.herrera@example.com', 'San Martín 245'
    UNION ALL SELECT 'Julieta', 'Castro', '3547001003', 'julieta.castro@example.com', 'Av. del Libertador 380'
    UNION ALL SELECT 'Tomás', 'Romero', '3547001004', 'tomas.romero@example.com', 'Sarmiento 415'
    UNION ALL SELECT 'Valentina', 'Suárez', '3547001005', 'valentina.suarez@example.com', 'Urquiza 520'
    UNION ALL SELECT 'Nicolás', 'Acosta', '3547001006', 'nicolas.acosta@example.com', 'Moreno 635'
    UNION ALL SELECT 'Martina', 'Medina', '3547001007', 'martina.medina@example.com', 'Mitre 740'
    UNION ALL SELECT 'Santiago', 'Pereyra', '3547001008', 'santiago.pereyra@example.com', 'Alvear 855'
    UNION ALL SELECT 'Agustina', 'Benítez', '3547001009', 'agustina.benitez@example.com', 'Italia 960'
    UNION ALL SELECT 'Franco', 'Quiroga', '3547001010', 'franco.quiroga@example.com', 'España 1075'
) AS datos
WHERE NOT EXISTS (
    SELECT 1 FROM cliente c WHERE c.telefono = datos.telefono
);

-- 2. Veterinarios ficticios. Se comprueba nombre y apellido para evitar duplicados.
INSERT INTO veterinario (nombre, apellido, especialidad)
SELECT datos.nombre, datos.apellido, datos.especialidad
FROM (
    SELECT 'Paula' nombre, 'Córdoba' apellido, 'Clínica general' especialidad
    UNION ALL SELECT 'Federico', 'Méndez', 'Cirugía'
    UNION ALL SELECT 'Natalia', 'Vega', 'Medicina felina'
    UNION ALL SELECT 'Andrés', 'Suárez', 'Traumatología'
    UNION ALL SELECT 'Romina', 'Figueroa', 'Animales exóticos'
) AS datos
WHERE NOT EXISTS (
    SELECT 1 FROM veterinario v
    WHERE v.nombre = datos.nombre AND v.apellido = datos.apellido
);

-- 3. Mascotas. Se vinculan con el cliente mediante su teléfono
-- y con la especie mediante su nombre, nunca mediante IDs supuestos.
INSERT INTO mascota (nombre, id_especie, id_cliente)
SELECT datos.nombre, e.id_especie, c.id_cliente
FROM (
    SELECT 'Mora' nombre, 'Perro' especie, '3547001001' telefono
    UNION ALL SELECT 'Toby', 'Perro', '3547001001'
    UNION ALL SELECT 'Olivia', 'Gato', '3547001002'
    UNION ALL SELECT 'Simón', 'Gato', '3547001003'
    UNION ALL SELECT 'Rocky', 'Perro', '3547001003'
    UNION ALL SELECT 'Kiwi', 'Ave', '3547001004'
    UNION ALL SELECT 'Nube', 'Gato', '3547001005'
    UNION ALL SELECT 'Dante', 'Perro', '3547001006'
    UNION ALL SELECT 'Cleo', 'Gato', '3547001006'
    UNION ALL SELECT 'Pipo', 'Roedor', '3547001007'
    UNION ALL SELECT 'Manchitas', 'Perro', '3547001008'
    UNION ALL SELECT 'Lola', 'Gato', '3547001008'
    UNION ALL SELECT 'Tito', 'Ave', '3547001009'
    UNION ALL SELECT 'Kira', 'Perro', '3547001010'
    UNION ALL SELECT 'Bowie', 'Gato', '3547001010'
) AS datos
INNER JOIN cliente c ON c.telefono = datos.telefono
INNER JOIN especie e ON e.nombre = datos.especie
WHERE NOT EXISTS (
    SELECT 1 FROM mascota m
    WHERE m.nombre = datos.nombre AND m.id_cliente = c.id_cliente
);

-- 4. Turnos ficticios: algunos históricos atendidos y otros futuros
-- pendientes/cancelados. Fechas relativas a CURDATE() para que el
-- conjunto siga siendo útil al ejecutarlo en otro momento.
-- Todos los horarios respetan intervalos de 30 minutos.
INSERT INTO turno (fecha, hora, motivo, estado, id_veterinario, id_mascota)
SELECT
    t.fecha,
    t.hora,
    t.motivo,
    t.estado,
    v.id_veterinario,
    m.id_mascota
FROM (
    SELECT DATE_SUB(CURDATE(), INTERVAL 10 DAY) fecha, '09:00:00' hora, 'Control general' motivo, 'Atendido' estado, 'Mora' mascota, '3547001001' telefono, 'Paula' vet_nombre, 'Córdoba' vet_apellido
    UNION ALL SELECT DATE_SUB(CURDATE(), INTERVAL 9 DAY), '10:00:00', 'Vacunación anual', 'Atendido', 'Olivia', '3547001002', 'Natalia', 'Vega'
    UNION ALL SELECT DATE_SUB(CURDATE(), INTERVAL 8 DAY), '11:30:00', 'Revisión dermatológica', 'Atendido', 'Rocky', '3547001003', 'Andrés', 'Suárez'
    UNION ALL SELECT DATE_SUB(CURDATE(), INTERVAL 7 DAY), '14:00:00', 'Control de alimentación', 'Atendido', 'Kiwi', '3547001004', 'Romina', 'Figueroa'
    UNION ALL SELECT DATE_SUB(CURDATE(), INTERVAL 5 DAY), '15:30:00', 'Consulta por decaimiento', 'Atendido', 'Nube', '3547001005', 'Federico', 'Méndez'
    UNION ALL SELECT DATE_ADD(CURDATE(), INTERVAL 1 DAY), '09:00:00', 'Control de rutina', 'Pendiente', 'Dante', '3547001006', 'Paula', 'Córdoba'
    UNION ALL SELECT DATE_ADD(CURDATE(), INTERVAL 2 DAY), '09:30:00', 'Revisión ocular', 'Pendiente', 'Cleo', '3547001006', 'Natalia', 'Vega'
    UNION ALL SELECT DATE_ADD(CURDATE(), INTERVAL 3 DAY), '10:00:00', 'Vacunación', 'Pendiente', 'Pipo', '3547001007', 'Romina', 'Figueroa'
    UNION ALL SELECT DATE_ADD(CURDATE(), INTERVAL 4 DAY), '10:30:00', 'Dolor en una pata', 'Pendiente', 'Manchitas', '3547001008', 'Andrés', 'Suárez'
    UNION ALL SELECT DATE_ADD(CURDATE(), INTERVAL 5 DAY), '11:00:00', 'Control de peso', 'Pendiente', 'Lola', '3547001008', 'Paula', 'Córdoba'
    UNION ALL SELECT DATE_ADD(CURDATE(), INTERVAL 6 DAY), '11:30:00', 'Consulta general', 'Pendiente', 'Tito', '3547001009', 'Romina', 'Figueroa'
    UNION ALL SELECT DATE_ADD(CURDATE(), INTERVAL 7 DAY), '14:00:00', 'Seguimiento', 'Pendiente', 'Kira', '3547001010', 'Federico', 'Méndez'
    UNION ALL SELECT DATE_ADD(CURDATE(), INTERVAL 8 DAY), '14:30:00', 'Problema digestivo', 'Pendiente', 'Bowie', '3547001010', 'Natalia', 'Vega'
    UNION ALL SELECT DATE_ADD(CURDATE(), INTERVAL 9 DAY), '15:00:00', 'Control post tratamiento', 'Pendiente', 'Toby', '3547001001', 'Andrés', 'Suárez'
    UNION ALL SELECT DATE_ADD(CURDATE(), INTERVAL 10 DAY), '15:30:00', 'Revisión preventiva', 'Pendiente', 'Simón', '3547001003', 'Paula', 'Córdoba'
    UNION ALL SELECT DATE_ADD(CURDATE(), INTERVAL 11 DAY), '09:00:00', 'Consulta de seguimiento', 'Cancelado', 'Mora', '3547001001', 'Federico', 'Méndez'
    UNION ALL SELECT DATE_ADD(CURDATE(), INTERVAL 12 DAY), '09:30:00', 'Control de rutina', 'Pendiente', 'Olivia', '3547001002', 'Natalia', 'Vega'
    UNION ALL SELECT DATE_ADD(CURDATE(), INTERVAL 13 DAY), '10:00:00', 'Revisión general', 'Pendiente', 'Rocky', '3547001003', 'Andrés', 'Suárez'
    UNION ALL SELECT DATE_ADD(CURDATE(), INTERVAL 14 DAY), '10:30:00', 'Control preventivo', 'Pendiente', 'Nube', '3547001005', 'Paula', 'Córdoba'
    UNION ALL SELECT DATE_ADD(CURDATE(), INTERVAL 15 DAY), '11:00:00', 'Consulta por apetito', 'Cancelado', 'Dante', '3547001006', 'Federico', 'Méndez'
) AS t
INNER JOIN cliente c ON c.telefono = t.telefono
INNER JOIN mascota m ON m.nombre = t.mascota AND m.id_cliente = c.id_cliente
INNER JOIN veterinario v ON v.nombre = t.vet_nombre AND v.apellido = t.vet_apellido
-- Evita volver a insertar exactamente el mismo turno de prueba,
-- incluso si su estado es Cancelado.
WHERE NOT EXISTS (
    SELECT 1 FROM turno existente
    WHERE existente.fecha = t.fecha
      AND existente.hora = t.hora
      AND existente.id_veterinario = v.id_veterinario
      AND existente.id_mascota = m.id_mascota
      AND existente.motivo = t.motivo
      AND existente.estado = t.estado
)
-- También evita conflictos con cualquier otro turno activo.
AND NOT EXISTS (
    SELECT 1 FROM turno existente
    WHERE existente.fecha = t.fecha
      AND existente.hora = t.hora
      AND existente.estado <> 'Cancelado'
      AND (
          existente.id_veterinario = v.id_veterinario
          OR existente.id_mascota = m.id_mascota
      )
);

COMMIT;

-- 5. Resumen para comprobar la carga.
SELECT 'Clientes' AS tabla, COUNT(*) AS registros FROM cliente
UNION ALL SELECT 'Especies', COUNT(*) FROM especie
UNION ALL SELECT 'Mascotas', COUNT(*) FROM mascota
UNION ALL SELECT 'Veterinarios', COUNT(*) FROM veterinario
UNION ALL SELECT 'Turnos', COUNT(*) FROM turno;
