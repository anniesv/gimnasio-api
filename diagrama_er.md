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
