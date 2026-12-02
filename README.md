# VetManager

Sistema de escritorio para la gestión de una veterinaria, desarrollado con **Python, Tkinter y MySQL**. Permite administrar clientes, mascotas, veterinarios y turnos desde una interfaz gráfica.

Proyecto integrador académico de la **Tecnicatura Superior en Desarrollo de Software (ISPC)**.

## Funcionalidades

- **Turnos:** listar, buscar, agendar, editar y eliminar turnos.
- **Disponibilidad:** verificar que un veterinario y una mascota no tengan otro turno activo en la misma fecha y hora.
- **Estados:** gestionar turnos pendientes, atendidos y cancelados. Los turnos cancelados no bloquean el horario.
- **Clientes:** registrar, consultar, modificar y eliminar clientes.
- **Mascotas:** administrar mascotas y consultar las asociadas a cada cliente.
- **Veterinarios:** registrar, consultar, modificar y eliminar profesionales.
- **Validaciones:** comprobar campos obligatorios, teléfono, correo electrónico, fechas y horarios antes de guardar.

La base de datos también incorpora restricciones para evitar que se asignen dos turnos activos al mismo veterinario o a la misma mascota en el mismo horario.

## Tecnologías

- **Python 3** — lógica de la aplicación.
- **Tkinter / ttk** — interfaz gráfica.
- **MySQL** — persistencia de datos.
- **mysql-connector-python** — conexión de Python con MySQL.
- **python-dotenv** — lectura de variables de entorno desde un archivo local `.env`.
- **SQL** — definición de tablas, relaciones, claves foráneas y restricciones.

## Estructura principal

```text
VetManager/
├── main.py
├── schemas.sql
├── datos_prueba.sql
├── requirements.txt
├── .env.example
├── .gitignore
├── db/
│   ├── conexion.py
│   ├── cliente_dao.py
│   ├── especie_dao.py
│   ├── mascota_dao.py
│   ├── turno_dao.py
│   └── veterinario_dao.py
├── views/
│   ├── ventana_clientes.py
│   ├── ventana_turnos.py
│   └── ventana_veterinarios.py
├── utils/
│   └── validaciones.py
└── tests/
    ├── test_validaciones.py
    ├── test_cliente_dao.py
    ├── test_especie_dao.py
    ├── test_mascota_dao.py
    ├── test_veterinario_dao.py
    └── test_turno_dao.py
```

- `main.py`: punto de entrada y ventana principal.
- `views/`: ventanas y formularios de la interfaz Tkinter.
- `db/`: conexión con MySQL y módulos DAO (*Data Access Object*) que encapsulan las consultas SQL.
- `utils/validaciones.py`: validaciones reutilizables de datos ingresados.
- `schemas.sql`: creación de la base de datos, tablas, relaciones, restricciones y datos iniciales de ejemplo.
- `datos_prueba.sql`: carga adicional de datos ficticios para ampliar el entorno de pruebas sin eliminar registros existentes.
- `tests/`: pruebas automatizadas de validaciones y operaciones de acceso a datos (DAO).

## Requisitos

- Python 3 instalado.
- MySQL Server **8.0.16 o superior**, instalado y en ejecución (se utilizan restricciones `CHECK` y columnas generadas).
- MySQL Workbench o cliente MySQL para ejecutar el script SQL.

En algunas distribuciones de Linux, Tkinter debe instalarse mediante el gestor de paquetes del sistema.

## Instalación y ejecución

### 1. Clonar el repositorio

```bash
git clone https://github.com/lucamsimoni-blip/VetManager.git
cd VetManager
```

### 2. Crear y activar un entorno virtual

**Windows (PowerShell):**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instalar dependencias

```bash
python -m pip install -r requirements.txt
```

### 4. Crear la base de datos

Ejecutá el archivo `schemas.sql` en MySQL Workbench o desde el cliente de MySQL. El script crea la base `vet_manager`, sus tablas, relaciones, restricciones y datos de ejemplo.

> **Importante:** `schemas.sql` está pensado para preparar una base nueva. Crea las tablas e inserta los datos iniciales; no lo ejecutes sobre una instalación que ya contiene esas tablas.

### 5. Configurar las credenciales

1. Copiá `.env.example` y creá un archivo llamado `.env` en la raíz del proyecto.
2. Completá las variables con los datos de tu instalación local de MySQL:

```env
DB_HOST=127.0.0.1
DB_USER=tu_usuario_mysql
DB_PASSWORD=tu_contraseña_mysql
DB_NAME=vet_manager
```

La aplicación carga estas variables desde `.env` mediante `python-dotenv`. El archivo `.env` está excluido del repositorio por `.gitignore`.

**Seguridad:** no publiques ni compartas tu archivo `.env`. Para el uso local, es preferible crear un usuario específico de MySQL con permisos únicamente sobre `vet_manager`, en lugar de utilizar la cuenta administrativa `root`.

### 6. Cargar datos adicionales para pruebas (opcional)

Si querés ampliar los registros de ejemplo de una base ya creada, ejecutá `datos_prueba.sql` desde MySQL Workbench después de seleccionar la base `vet_manager`. El script agrega clientes, mascotas, veterinarios y turnos ficticios; no elimina los datos existentes y evita insertar nuevamente los mismos registros de prueba.

### 7. Ejecutar la aplicación

Desde la carpeta raíz del proyecto:

```bash
python main.py
```

## Modelo de datos

La base de datos utiliza cinco tablas principales:

| Tabla | Responsabilidad |
|---|---|
| `cliente` | Datos de contacto de la persona responsable. |
| `mascota` | Mascotas y relaciones con cliente y especie. |
| `especie` | Catálogo de especies. |
| `veterinario` | Datos de los profesionales. |
| `turno` | Fecha, hora, motivo, estado y relaciones con mascota y veterinario. |

Las claves foráneas mantienen las relaciones entre las entidades. Las restricciones únicas de la tabla `turno`, junto con las columnas generadas para turnos no cancelados, impiden asignar el mismo horario a un veterinario o a una mascota en más de un turno activo. Al cancelar un turno, ese horario vuelve a quedar disponible.

## Flujo de la aplicación

1. La persona usuaria interactúa con una ventana Tkinter.
2. La vista realiza validaciones de los datos ingresados.
3. La vista invoca la operación correspondiente del DAO.
4. El DAO solicita una conexión a través de `db/conexion.py`.
5. El DAO ejecuta la consulta SQL y confirma o revierte los cambios cuando corresponde.
6. La interfaz informa el resultado y actualiza los datos mostrados.

## Consideraciones y alcance actual

- Los horarios se generan en intervalos de 30 minutos, dentro de la franja de atención de 08:00 a 18:30.
- El formulario ofrece fechas desde el día actual para los próximos 30 días.
- Al crear un turno no se permiten fechas pasadas. Al editar un turno existente sí se permite conservar o modificar una fecha histórica.
- Los turnos de ejemplo de `schemas.sql` utilizan fechas relativas a `CURDATE()` y horarios compatibles con los intervalos de 30 minutos de la interfaz.
- Si una operación falla, revisá la salida de la terminal para consultar el detalle técnico del error.
- El proyecto es una aplicación académica de escritorio; no expone actualmente una API REST ni contempla autenticación de usuarios.

## Integrantes

- **Luca Simoni** — Coordinación / Acceso a datos.
- **Fernando Quarín** — Modelo de datos.
- **Gustavo García Quintero** — Interfaz.
- **Joaquín Zalazar** — Validaciones / Documentación y pruebas.

## Pruebas automatizadas

El proyecto incluye pruebas automatizadas para las validaciones y las operaciones DAO. Las pruebas utilizan mocks, por lo que no requieren iniciar MySQL ni abrir la interfaz gráfica.

Con el entorno virtual activado e instaladas las dependencias, ejecutá desde la carpeta raíz:

```bash
python -m pytest -v
```
