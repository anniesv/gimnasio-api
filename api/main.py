import os
from datetime import date, time
from typing import Optional
import psycopg2
from psycopg2.extras import RealDictCursor
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="GIMNASIO API")

def get_db_connection():
    return psycopg2.connect(
        os.getenv("DATABASE_URL"),              #Conexión a la base de datos PostgreSQL 
        cursor_factory=RealDictCursor
    )



@app.get("/")
def health_check():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT version();")
    version = cur.fetchone()["version"]     #Obtiene un JSON con la version de la base de datos
    cur.close()
    conn.close()
    return {"status": "Conectado a PostgreSQL", "db_version": version}



"""      CRUD. 
CRUD son las siglas de Create (Crear), Read (Leer), Update (Actualizar) y Delete (Eliminar)
Sirven como el puente estándar para gestionar el ciclo de vida completo de los datos
"""
#         MIEMBROS
#Modelo de datos para un miembro del gimnasio
class Member(BaseModel):
    id: Optional[int] = None
    nombre: str
    apellido: str
    email: str
    telefono: str
    fecha_nacimiento: Optional[date] = None
    fecha_registro: date
    activo: bool = True
    id_plan: int

#   1. READ (lee todos los miembros)
@app.get("/miembros", tags=["CRUD Miembros"])
def obtener_miembros():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM miembros ORDER BY id_miembro;")
    miembros = cur.fetchall()
    cur.close()
    conn.close()
    return miembros

#  2. READ (lee un miembro por id)
@app.get("/miembros/{id_miembro}", tags=["CRUD Miembros"])
def obtener_miembro(id_miembro: int):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM miembros WHERE id_miembro = %s;", (id_miembro,))
    miembro = cur.fetchone()
    cur.close()
    conn.close()
    if miembro is None:
        raise HTTPException(status_code=404, detail="Miembro no encontrado")
    return miembro

# 3. CREATE (crea un nuevo miembro)
@app.post("/miembros", tags=["CRUD Miembros"])
def crear_miembro(miembro: Member):
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            """INSERT INTO miembros (nombre, apellido, email, telefono, fecha_nacimiento, fecha_registro, activo, id_plan) 
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s) RETURNING id_miembro;""",
            (miembro.nombre,
                miembro.apellido,
                miembro.email,
                miembro.telefono,
                miembro.fecha_nacimiento,
                miembro.fecha_registro,
                miembro.activo,
                miembro.id_plan
            ),
        )
        nuevo = cur.fetchone()
        conn.commit()
    except psycopg2.Error as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e.pgerror))
    finally:
        cur.close()
        conn.close()
    return {"id_miembro": nuevo["id_miembro"], "message": "Miembro creado exitosamente"}


# 4. UPDATE (actualiza un miembro existente)
@app.put("/miembros/{id_miembro}", tags=["CRUD Miembros"])
def actualizar_miembro(id_miembro: int, miembro: Member):
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            """UPDATE miembros
            SET nombre = %s, apellido = %s, email = %s, telefono = %s, fecha_nacimiento = %s, fecha_registro = %s, activo = %s, id_plan = %s
            WHERE id_miembro = %s 
            RETURNING id_miembro;"""
        ,(
            miembro.nombre,
            miembro.apellido,
            miembro.email,
            miembro.telefono,
            miembro.fecha_nacimiento,
            miembro.fecha_registro,
            miembro.activo,
            miembro.id_plan,
            id_miembro
        ),
        )
        actualizado = cur.fetchone()
        conn.commit()
    except psycopg2.Error as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e.pgerror))
    finally:
        cur.close()
        conn.close()

    if actualizado is None:
        raise HTTPException(status_code=404, detail="Miembro no encontrado")
    
    return {"id_miembro": actualizado["id_miembro"], "message": "Miembro actualizado exitosamente"}

# 5. DELETE (elimina un miembro existente)
@app.delete("/miembros/{id_miembro}", tags=["CRUD Miembros"])
def eliminar_miembro(id_miembro: int):
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("DELETE FROM miembros WHERE id_miembro = %s RETURNING id_miembro;", (id_miembro,))
        eliminado = cur.fetchone()
        conn.commit()

    except psycopg2.Error as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e.pgerror))
    finally:
        cur.close()
        conn.close()
    if eliminado is None:
        raise HTTPException(status_code=404, detail="Miembro no encontrado")

    return {"id_miembro": eliminado["id_miembro"], "message": "Miembro eliminado exitosamente"}


#         PLANES
#Modelo de datos para un plan del gimnasio

"""id_plan        SERIAL PRIMARY KEY,
    nombre         VARCHAR(50)   NOT NULL UNIQUE,
    precio         NUMERIC(8,2)  NOT NULL CHECK (precio > 0),
    duracion_dias  INT           NOT NULL CHECK (duracion_dias > 0)"""

class Plan(BaseModel):
    id: Optional[int] = None
    nombre: str
    precio: float
    duracion_dias: int

#   1. READ (lee todos los planes)
@app.get("/planes", tags=["CRUD Planes"])
def obtener_planes():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM planes ORDER BY id_plan;")
    planes = cur.fetchall()
    cur.close()
    conn.close()
    return planes

#  2. READ (lee un plan por id)
@app.get("/planes/{id_plan}", tags=["CRUD Planes"])
def obtener_plan(id_plan: int):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM planes WHERE id_plan = %s;", (id_plan,))
    plan = cur.fetchone()
    cur.close()
    conn.close()
    if plan is None:
        raise HTTPException(status_code=404, detail="Plan no encontrado")
    return plan

# 3. CREATE (crea un nuevo plan)
@app.post("/planes", tags=["CRUD Planes"])
def crear_plan(plan: Plan):
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            """INSERT INTO planes (nombre, precio, duracion_dias) 
            VALUES (%s, %s, %s) 
            RETURNING id_plan;""",
            (plan.nombre,
                plan.precio,
                plan.duracion_dias
            ),
        )
        nuevo = cur.fetchone()
        conn.commit()
    except psycopg2.Error as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e.pgerror))
    finally:
        cur.close()
        conn.close()
    return {"id_plan": nuevo["id_plan"], "message": "Plan creado exitosamente"}


# 4. UPDATE (actualiza un plan existente)
@app.put("/planes/{id_plan}", tags=["CRUD Planes"])
def actualizar_plan(id_plan: int, plan: Plan):
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            """UPDATE planes
            SET nombre = %s, precio= %s, duracion_dias= %s
            WHERE id_plan = %s
            RETURNING id_plan;"""
        ,(
            plan.nombre,
            plan.precio,
            plan.duracion_dias,
            id_plan
        ),
        )
        actualizado = cur.fetchone()
        conn.commit()
    except psycopg2.Error as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e.pgerror))
    finally:
        cur.close()
        conn.close()

    if actualizado is None:
        raise HTTPException(status_code=404, detail="Plan no encontrado")
    
    return {"id_plan": actualizado["id_plan"], "message": "Plan actualizado exitosamente"}

# 5. DELETE (elimina un plan existente)
@app.delete("/planes/{id_plan}", tags=["CRUD Planes"])
def eliminar_plan(id_plan: int):
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("DELETE FROM planes WHERE id_plan = %s RETURNING id_plan;", (id_plan,))
        eliminado = cur.fetchone()
        conn.commit()

    except psycopg2.Error as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e.pgerror))
    finally:
        cur.close()
        conn.close()
    if eliminado is None:
        raise HTTPException(status_code=404, detail="Plan no encontrado")

    return {"id_plan": eliminado["id_plan"], "message": "Plan eliminado exitosamente"}




#         Pagos
#Modelo de datos para un pago del gimnasio

""" id_pago     SERIAL PRIMARY KEY,
    id_miembro  INT          NOT NULL REFERENCES miembros(id_miembro) ON DELETE CASCADE,
    id_plan     INT          NOT NULL REFERENCES planes(id_plan),
    monto       NUMERIC(8,2) NOT NULL CHECK (monto > 0),
    fecha_pago  DATE         NOT NULL DEFAULT CURRENT_DATE,
    metodo      VARCHAR(20)  NOT NULL CHECK (metodo IN ('efectivo','tarjeta','transferencia'))"""

class Pagos(BaseModel):
    id_pago: Optional[int] = None
    id_miembro: int
    id_plan: int
    monto: float
    fecha_pago: date
    metodo: str

#   1. READ (lee todos los pagos)
@app.get("/pagos", tags=["CRUD Pagos"])
def obtener_pagos():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM pagos ORDER BY id_pago;")
    pagos = cur.fetchall()
    cur.close()
    conn.close()
    return pagos

#  2. READ (lee un pago por id)
@app.get("/pagos/{id_pago}", tags=["CRUD Pagos"])
def obtener_pago(id_pago: int):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM pagos WHERE id_pago = %s;", (id_pago,))
    pago = cur.fetchone()
    cur.close()
    conn.close()
    if pago is None:
        raise HTTPException(status_code=404, detail="Pago no encontrado")
    return pago

# 3. CREATE (crea un nuevo pago)
@app.post("/pagos", tags=["CRUD Pagos"])
def crear_pago(pago: Pagos):
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            """INSERT INTO pagos (id_miembro, id_plan, monto, fecha_pago, metodo) 
            VALUES (%s, %s, %s, %s, %s) 
            RETURNING id_pago;"""
            ,(
                pago.id_miembro,
                pago.id_plan,
                pago.monto,
                pago.fecha_pago,
                pago.metodo
            )
        )
        nuevo = cur.fetchone()
        conn.commit()
    except psycopg2.Error as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e.pgerror))
    finally:
        cur.close()
        conn.close()
    return {"id_pago": nuevo["id_pago"], "message": "Pago creado exitosamente"}


# 4. UPDATE (actualiza un pago existente)
@app.put("/pagos/{id_pago}", tags=["CRUD Pagos"])
def actualizar_pago(id_pago: int, pago: Pagos):
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            """UPDATE pagos
            SET id_miembro = %s, id_plan = %s, monto = %s, fecha_pago = %s, metodo = %s
            WHERE id_pago = %s
            RETURNING id_pago;"""
        ,(
            pago.id_miembro,
            pago.id_plan,
            pago.monto,
            pago.fecha_pago,
            pago.metodo,
            id_pago
        )
        )
        actualizado = cur.fetchone()
        conn.commit()
    except psycopg2.Error as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e.pgerror))
    finally:
        cur.close()
        conn.close()

    if actualizado is None:
        raise HTTPException(status_code=404, detail="Pago no encontrado")
    
    return {"id_pago": actualizado["id_pago"], "message": "Pago actualizado exitosamente"}

# 5. DELETE (elimina un pago existente)
@app.delete("/pagos/{id_pago}", tags=["CRUD Pagos"])
def eliminar_pago(id_pago: int):
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("DELETE FROM pagos WHERE id_pago = %s RETURNING id_pago;", (id_pago,))
        eliminado = cur.fetchone()
        conn.commit()

    except psycopg2.Error as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e.pgerror))
    finally:
        cur.close()
        conn.close()
    if eliminado is None:
        raise HTTPException(status_code=404, detail="Pago no encontrado")

    return {"id_pago": eliminado["id_pago"], "message": "Pago eliminado exitosamente"}



#         Clases
#Modelo de datos para una clase del gimnasio

""" id_clase     SERIAL PRIMARY KEY,
    nombre       VARCHAR(60) NOT NULL,
    instructor   VARCHAR(80) NOT NULL,
    dia_semana   VARCHAR(10) NOT NULL,
    hora_inicio  TIME        NOT NULL,
    cupo_maximo  INT         NOT NULL CHECK (cupo_maximo > 0)"""

class Clases(BaseModel):
    id_clase: Optional[int] = None
    nombre: str
    instructor: str
    dia_semana: str
    hora_inicio: time
    cupo_maximo: int

#   1. READ (lee todos los clases)
@app.get("/clases", tags=["CRUD Clases"])
def obtener_clases():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM clases ORDER BY id_clase;")
    clases = cur.fetchall()
    cur.close()
    conn.close()
    return clases

#  2. READ (lee un clase por id)
@app.get("/clases/{id_clase}", tags=["CRUD Clases"])
def obtener_clase(id_clase: int):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM clases WHERE id_clase = %s;", (id_clase,))
    clase = cur.fetchone()
    cur.close()
    conn.close()
    if clase is None:
        raise HTTPException(status_code=404, detail="Clase no encontrada")
    return clase

# 3. CREATE (crea una nueva clase)
@app.post("/clases", tags=["CRUD Clases"])
def crear_clase(clase: Clases):
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            """INSERT INTO clases (nombre, instructor, dia_semana, hora_inicio, cupo_maximo) 
            VALUES (%s, %s, %s, %s, %s) 
            RETURNING id_clase;""",
            (clase.nombre,
                clase.instructor,
                clase.dia_semana,
                clase.hora_inicio,
                clase.cupo_maximo
            ),
        )
        nuevo = cur.fetchone()
        conn.commit()
    except psycopg2.Error as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e.pgerror))
    finally:
        cur.close()
        conn.close()
    return {"id_clase": nuevo["id_clase"], "message": "Clase creada exitosamente"}


# 4. UPDATE (actualiza un clase existente)
@app.put("/clases/{id_clase}", tags=["CRUD Clases"])
def actualizar_clase(id_clase: int, clase: Clases):
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            """UPDATE clases
            SET nombre = %s, instructor = %s, dia_semana = %s, hora_inicio = %s, cupo_maximo = %s
            WHERE id_clase = %s
            RETURNING id_clase;"""
        ,(
            clase.nombre,
            clase.instructor,
            clase.dia_semana,
            clase.hora_inicio,
            clase.cupo_maximo,
            id_clase
        ),
        )
        actualizado = cur.fetchone()
        conn.commit()
    except psycopg2.Error as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e.pgerror))
    finally:
        cur.close()
        conn.close()

    if actualizado is None:
        raise HTTPException(status_code=404, detail="Clase no encontrada")
    
    return {"id_clase": actualizado["id_clase"], "message": "Clase actualizada exitosamente"}

# 5. DELETE (elimina un clase existente)
@app.delete("/clases/{id_clase}", tags=["CRUD Clases"])
def eliminar_clase(id_clase: int):
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("DELETE FROM clases WHERE id_clase = %s RETURNING id_clase;", (id_clase,))
        eliminado = cur.fetchone()
        conn.commit()

    except psycopg2.Error as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e.pgerror))
    finally:
        cur.close()
        conn.close()
    if eliminado is None:
        raise HTTPException(status_code=404, detail="Clase no encontrada")

    return {"id_clase": eliminado["id_clase"], "message": "Clase eliminada exitosamente"}





#         Inscripciones
#Modelo de datos para una inscripcion del gimnasio

""" id_inscripcion     SERIAL PRIMARY KEY,
    id_miembro         INT  NOT NULL REFERENCES miembros(id_miembro) ON DELETE CASCADE,
    id_clase           INT  NOT NULL REFERENCES clases(id_clase) ON DELETE CASCADE,
    fecha_inscripcion  DATE NOT NULL DEFAULT CURRENT_DATE,
    UNIQUE (id_miembro, id_clase)"""

class Inscripciones(BaseModel):
    id_inscripcion: Optional[int] = None
    id_miembro: int
    id_clase: int
    fecha_inscripcion: date


#   1. READ (lee todos los inscripciones)
@app.get("/inscripciones", tags=["CRUD Inscripciones"])
def obtener_inscripciones():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM inscripciones ORDER BY id_inscripcion;")
    inscripciones = cur.fetchall()
    cur.close()
    conn.close()
    return inscripciones

#  2. READ (lee un inscripcion por id)
@app.get("/inscripciones/{id_inscripcion}", tags=["CRUD Inscripciones"])
def obtener_inscripcion(id_inscripcion: int):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM inscripciones WHERE id_inscripcion = %s;", (id_inscripcion,))
    inscripcion = cur.fetchone()
    cur.close()
    conn.close()
    if inscripcion is None:
        raise HTTPException(status_code=404, detail="Inscripcion no encontrada")
    return inscripcion

# 3. CREATE (crea una nueva inscripcion)
@app.post("/inscripciones", tags=["CRUD Inscripciones"])
def crear_inscripcion(inscripcion: Inscripciones):
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            """INSERT INTO inscripciones (id_miembro, id_clase, fecha_inscripcion) 
            VALUES (%s, %s, %s) 
            RETURNING id_inscripcion;""",
            (inscripcion.id_miembro,
                inscripcion.id_clase,
                inscripcion.fecha_inscripcion
            ),
        )
        nuevo = cur.fetchone()
        conn.commit()
    except psycopg2.Error as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e.pgerror))
    finally:
        cur.close()
        conn.close()
    return {"id_inscripcion": nuevo["id_inscripcion"], "message": "Inscripcion creada exitosamente"}



# 4. UPDATE (actualiza un inscripcion existente)
@app.put("/inscripciones/{id_inscripcion}", tags=["CRUD Inscripciones"])
def actualizar_inscripcion(id_inscripcion: int, inscripcion: Inscripciones):
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            """UPDATE inscripciones
            SET id_miembro = %s, id_clase = %s, fecha_inscripcion = %s
            WHERE id_inscripcion = %s
            RETURNING id_inscripcion;"""
        ,(
            inscripcion.id_miembro,
            inscripcion.id_clase,
            inscripcion.fecha_inscripcion,
            id_inscripcion
        ),
        )
        actualizado = cur.fetchone()
        conn.commit()
    except psycopg2.Error as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e.pgerror))
    finally:
        cur.close()
        conn.close()

    if actualizado is None:
        raise HTTPException(status_code=404, detail="Inscripcion no encontrada")

    return {"id_inscripcion": actualizado["id_inscripcion"], "message": "Inscripcion actualizada exitosamente"}     

# 5. DELETE (elimina un inscripcion existente)
@app.delete("/inscripciones/{id_inscripcion}", tags=["CRUD Inscripciones"])
def eliminar_inscripcion(id_inscripcion: int):
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("DELETE FROM inscripciones WHERE id_inscripcion = %s RETURNING id_inscripcion;", (id_inscripcion,))
        eliminado = cur.fetchone()
        conn.commit()

    except psycopg2.Error as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e.pgerror))
    finally:
        cur.close()
        conn.close()
    if eliminado is None:
        raise HTTPException(status_code=404, detail="Inscripcion no encontrada")

    return {"id_inscripcion": eliminado["id_inscripcion"], "message": "Inscripcion eliminada exitosamente"}




#        10 CONSULTAS ADICIONALES

# funcion auxiliar para ejecutar consultas y devolver resultados
def ejecutar_consulta(sql: str, params: Optional[tuple] = None):
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute(sql, params)
        results = cur.fetchall()
        return results
    except psycopg2.Error as e:
        raise HTTPException(status_code=400, detail=str(e.pgerror))
    finally:
        cur.close()
        conn.close()

#-- 1. Miembros con el nombre de su plan (JOIN)
@app.get("/consultas/miembros_con_planes", tags=["Consultas Adicionales"])
def obtener_miembros_con_planes():
    sql="""SELECT m.id_miembro, m.nombre, m.apellido, p.nombre AS plan, p.precio
        FROM miembros m
        JOIN planes p ON p.id_plan = m.id_plan
        ORDER BY m.id_miembro;"""
    return ejecutar_consulta(sql)


#-- 2. Ingresos totales por mes (GROUP BY + SUM)
@app.get("/consultas/ingresos_por_mes", tags=["Consultas Adicionales"])
def ingresosxmes():
    sql= """SELECT to_char(fecha_pago, 'YYYY-MM') AS mes, SUM(monto) AS ingresos
        FROM pagos
        GROUP BY mes
        ORDER BY mes;"""
    return ejecutar_consulta(sql)

#-- 3. Ingresos por plan (JOIN + GROUP BY)
@app.get("/consultas/ingresos-plan", tags=["Consultas Adicionales"])
def ingresos_por_plan():
    sql = """SELECT pl.nombre AS plan, COUNT(*) AS num_pagos, SUM(pg.monto) AS total
        FROM pagos pg
        JOIN planes pl ON pl.id_plan = pg.id_plan
        GROUP BY pl.nombre
        ORDER BY total DESC;"""
    return ejecutar_consulta(sql)

#-- 4. Clases con inscritos y cupos disponibles (LEFT JOIN)
@app.get("/consultas/clases-con-inscritos", tags=["Consultas Adicionales"])
def clases_con_inscritos():
    sql = """  SELECT c.nombre, c.cupo_maximo,
                    COUNT(i.id_inscripcion) AS inscritos,
                    c.cupo_maximo - COUNT(i.id_inscripcion) AS cupos_disponibles
                FROM clases c
                LEFT JOIN inscripciones i ON i.id_clase = c.id_clase
                GROUP BY c.id_clase, c.nombre, c.cupo_maximo
                ORDER BY c.nombre;"""
    return ejecutar_consulta(sql)

#-- 5. Miembros sin ninguna inscripción a clases (LEFT JOIN + IS NULL)
@app.get("/consultas/miembros-sin-inscripciones", tags=["Consultas Adicionales"])
def miembros_sin_inscripciones():
    sql ="""SELECT m.id_miembro, m.nombre, m.apellido
            FROM miembros m
            LEFT JOIN inscripciones i ON i.id_miembro = m.id_miembro
            WHERE i.id_inscripcion IS NULL;"""
    return ejecutar_consulta(sql)

#-- 6. Clase más popular (ORDER BY + LIMIT)
@app.get("/consultas/clase-mas-popular", tags=["Consultas Adicionales"])
def clase_mas_popular():
    sql ="""SELECT c.nombre, COUNT(*) AS inscritos
        FROM clases c
        JOIN inscripciones i ON i.id_clase = c.id_clase
        GROUP BY c.nombre
        ORDER BY inscritos DESC
        LIMIT 1;"""
    return ejecutar_consulta(sql)

#-- 7. Miembros que han pagado más que el promedio (subconsulta + HAVING)
@app.get("/consultas/miembros-por-encima-promedio", tags=["Consultas Adicionales"])
def miembros_por_encima_promedio():
    sql = """SELECT m.nombre, m.apellido, SUM(pg.monto) AS total_pagado
        FROM miembros m
        JOIN pagos pg ON pg.id_miembro = m.id_miembro
        GROUP BY m.id_miembro, m.nombre, m.apellido
        HAVING SUM(pg.monto) > (
            SELECT AVG(total) FROM (
                SELECT SUM(monto) AS total FROM pagos GROUP BY id_miembro
            ) t
        );"""
    return ejecutar_consulta(sql)

#-- 8. Miembros con membresía vencida (último pago + duración del plan < hoy)
@app.get("/consultas/miembros-con-membresia-vencida", tags=["Consultas Adicionales"])
def miembros_con_membresia_vencida():
    sql = """SELECT m.nombre, m.apellido,
            MAX(pg.fecha_pago + pl.duracion_dias) AS fecha_vencimiento
        FROM miembros m
        JOIN pagos pg ON pg.id_miembro = m.id_miembro
        JOIN planes pl ON pl.id_plan = pg.id_plan
        GROUP BY m.id_miembro, m.nombre, m.apellido
        HAVING MAX(pg.fecha_pago + pl.duracion_dias) < CURRENT_DATE;"""
    return ejecutar_consulta(sql)

#-- 9. Clases llenas (HAVING compara contra el cupo)
@app.get("/consultas/clases-llenas", tags=["Consultas Adicionales"])
def clases_llenas():
    sql = """SELECT c.nombre, c.cupo_maximo, COUNT(i.id_inscripcion) AS inscritos
        FROM clases c
        JOIN inscripciones i ON i.id_clase = c.id_clase
        GROUP BY c.id_clase, c.nombre, c.cupo_maximo
        HAVING COUNT(i.id_inscripcion) >= c.cupo_maximo;"""
    return ejecutar_consulta(sql)

#-- 10. Horario de un miembro específico (3 tablas con JOIN)
@app.get("/consultas/horario-miembro", tags=["Consultas Adicionales"])
def horario_miembro(id_miembro: int):
    sql = """SELECT m.nombre, c.nombre AS clase, c.dia_semana, c.hora_inicio, c.instructor
        FROM miembros m
        JOIN inscripciones i ON i.id_miembro = m.id_miembro
        JOIN clases c ON c.id_clase = i.id_clase
        WHERE m.id_miembro = %s
        ORDER BY c.dia_semana, c.hora_inicio;
        """
    return ejecutar_consulta(sql, (id_miembro,))