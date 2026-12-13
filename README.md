# Proyecto Final: API de Gestión de Gimnasio (PostgreSQL + FastAPI + Docker)

Backend para la administración de un gimnasio. Gestiona planes, miembros, pagos, clases e inscripciones a través de una base de datos relacional PostgreSQL conectada a una API REST.

## Descripción de los elementos del proyecto
- **Backend:** Python 3.12 + FastAPI + Uvicorn
- **Base de datos:** PostgreSQL 16
- **Contenedores:** Docker & Docker Compose

## Estructura del Proyecto
```text
Proyecto BD/
├── docker-compose.yml   # Orquestación de los contenedores (DB + API)
├── README.md            # Documentación del proyecto
├── db/
│   └── init.sql         # Creación de las 5 tablas y datos de prueba
└── api/
    ├── Dockerfile       # Imagen de la API en Python
    ├── requirements.txt # Dependencias de Python
    └── main.py          # Endpoints (CRUD + 10 consultas clave)
```

## Modelo Entidad-Relación (5 Tablas)
```mermaid
erDiagram
    PLANES ||--o{ MIEMBROS : "tiene"
    PLANES ||--o{ PAGOS : "se paga con"
    MIEMBROS ||--o{ PAGOS : "realiza"
    MIEMBROS ||--o{ INSCRIPCIONES : "hace"
    CLASES ||--o{ INSCRIPCIONES : "recibe"

    PLANES {
        int id_plan PK
        varchar nombre
        numeric precio
        int duracion_dias
    }
    MIEMBROS {
        int id_miembro PK
        varchar nombre
        varchar apellido
        varchar email
        varchar telefono
        date fecha_nacimiento
        date fecha_registro
        boolean activo
        int id_plan FK
    }
    PAGOS {
        int id_pago PK
        int id_miembro FK
        int id_plan FK
        numeric monto
        date fecha_pago
        varchar metodo
    }
    CLASES {
        int id_clase PK
        varchar nombre
        varchar instructor
        varchar dia_semana
        time hora_inicio
        int cupo_maximo
    }
    INSCRIPCIONES {
        int id_inscripcion PK
        int id_miembro FK
        int id_clase FK
        date fecha_inscripcion
    }
```

## Definición de Tipos por Tabla

### 1. Tabla `planes`
| Columna | Tipo de Dato | Restricciones | Descripción |
| :--- | :--- | :--- | :--- |
| `id_plan` | `SERIAL` | `PRIMARY KEY` | Identificador único del plan |
| `nombre` | `VARCHAR(50)` | `NOT NULL`, `UNIQUE` | Nombre del plan de membresía |
| `precio` | `NUMERIC(8,2)` | `NOT NULL`, `CHECK (precio > 0)` | Costo del plan |
| `duracion_dias` | `INT` | `NOT NULL`, `CHECK (duracion_dias > 0)` | Vigencia del plan en días |

### 2. Tabla `miembros`
| Columna | Tipo de Dato | Restricciones | Descripción |
| :--- | :--- | :--- | :--- |
| `id_miembro` | `SERIAL` | `PRIMARY KEY` | Identificador único del miembro |
| `nombre` | `VARCHAR(50)` | `NOT NULL` | Nombre(s) del miembro |
| `apellido` | `VARCHAR(50)` | `NOT NULL` | Apellido(s) del miembro |
| `email` | `VARCHAR(100)` | `NOT NULL`, `UNIQUE` | Correo electrónico |
| `telefono` | `VARCHAR(20)` | `NOT NULL` | Teléfono de contacto |
| `fecha_nacimiento` | `DATE` | Opcional (`NULL`) | Fecha de nacimiento |
| `fecha_registro` | `DATE` | `NOT NULL`, `DEFAULT CURRENT_DATE` | Fecha de alta en el gimnasio |
| `activo` | `BOOLEAN` | `NOT NULL`, `DEFAULT TRUE` | Estado actual del miembro |
| `id_plan` | `INT` | `NOT NULL`, `FK -> planes(id_plan)` | Plan contratado |

### 3. Tabla `pagos`
| Columna | Tipo de Dato | Restricciones | Descripción |
| :--- | :--- | :--- | :--- |
| `id_pago` | `SERIAL` | `PRIMARY KEY` | Identificador único del pago |
| `id_miembro` | `INT` | `NOT NULL`, `FK -> miembros(id_miembro) ON DELETE CASCADE` | Miembro que realiza el pago |
| `id_plan` | `INT` | `NOT NULL`, `FK -> planes(id_plan)` | Plan correspondiente al pago |
| `monto` | `NUMERIC(8,2)` | `NOT NULL`, `CHECK (monto > 0)` | Cantidad pagada |
| `fecha_pago` | `DATE` | `NOT NULL`, `DEFAULT CURRENT_DATE` | Fecha en que se registró el pago |
| `metodo` | `VARCHAR(20)` | `NOT NULL`, `CHECK (metodo IN ('efectivo','tarjeta','transferencia'))` | Forma de pago |

### 4. Tabla `clases`
| Columna | Tipo de Dato | Restricciones | Descripción |
| :--- | :--- | :--- | :--- |
| `id_clase` | `SERIAL` | `PRIMARY KEY` | Identificador único de la clase |
| `nombre` | `VARCHAR(60)` | `NOT NULL` | Nombre de la disciplina o clase |
| `instructor` | `VARCHAR(80)` | `NOT NULL` | Nombre del instructor |
| `dia_semana` | `VARCHAR(10)` | `NOT NULL` | Día en que se imparte |
| `hora_inicio` | `TIME` | `NOT NULL` | Hora de inicio de la clase |
| `cupo_maximo` | `INT` | `NOT NULL`, `CHECK (cupo_maximo > 0)` | Límite de alumnos permitidos |

### 5. Tabla `inscripciones`
| Columna | Tipo de Dato | Restricciones | Descripción |
| :--- | :--- | :--- | :--- |
| `id_inscripcion` | `SERIAL` | `PRIMARY KEY` | Identificador único de la inscripción |
| `id_miembro` | `INT` | `NOT NULL`, `FK -> miembros(id_miembro) ON DELETE CASCADE` | Miembro inscrito |
| `id_clase` | `INT` | `NOT NULL`, `FK -> clases(id_clase) ON DELETE CASCADE` | Clase a la que se inscribe |
| `fecha_inscripcion` | `DATE` | `NOT NULL`, `DEFAULT CURRENT_DATE` | Fecha de inscripción |
*(Restricción compuesta: `UNIQUE (id_miembro, id_clase)` para evitar inscripciones duplicadas).*

## Instrucciones de ejecución

### Requisitos previos
- Tener instalado **Docker Desktop** (y que esté en ejecución).

### Pasos
1. Clonar o descargar este repositorio y abrir una terminal en la carpeta raíz.
2. Levantar los contenedores:
   ```bash
   docker compose up --build -d
   ```
3. Abrir la documentación interactiva (Swagger UI) en el navegador:
   http://localhost:8000/docs
4. Para verificar la conexión a la base de datos, ejecutar el endpoint `GET /`.

### Detener el proyecto
- Para apagar los contenedores conservando los datos usar:
  ```bash
  docker compose down
  ```
- Para apagar y reiniciar la base de datos desde cero:
  ```bash
  docker compose down -v
  ```

## Endpoints Disponibles

### CRUD Completo
Cada recurso cuenta con operaciones `GET` (todos y por ID), `POST`, `PUT` y `DELETE`:

| Recurso | Ruta base | Descripción |
| :--- | :--- | :--- |
| **Miembros** | `/miembros` | Gestión de socios del gimnasio |
| **Planes** | `/planes` | Tipos de membresía, precios y duración |
| **Pagos** | `/pagos` | Registro de cobros y métodos de pago |
| **Clases** | `/clases` | Catálogo de clases, instructores y cupos |
| **Inscripciones** | `/inscripciones` | Relación de miembros inscritos a clases |

### 10 Consultas Clave (Reportes)

| # | Endpoint | Descripción |
| :--- | :--- | :--- |
| 1 | `GET /consultas/miembros-planes` | Miembros con el nombre y precio de su plan |
| 2 | `GET /consultas/ingresos-mes` | Ingresos totales agrupados por mes |
| 3 | `GET /consultas/ingresos-plan` | Cantidad de pagos e ingresos por plan |
| 4 | `GET /consultas/cupos-clases` | Clases con total de inscritos y cupos disponibles |
| 5 | `GET /consultas/miembros-sin-clases` | Miembros sin ninguna inscripción |
| 6 | `GET /consultas/clase-popular` | Clase con mayor número de inscritos |
| 7 | `GET /consultas/miembros-sobre-promedio` | Miembros que han pagado más que el promedio |
| 8 | `GET /consultas/membresias-vencidas` | Miembros cuya membresía ya venció |
| 9 | `GET /consultas/clases-llenas` | Clases que alcanzaron su cupo máximo |
| 10 | `GET /consultas/horario-miembro/{id_miembro}` | Horario de clases de un miembro específico |