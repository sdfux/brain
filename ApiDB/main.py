import mysql.connector
import json

from decouple import config
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Union, Optional
from datetime import datetime
from twilio.rest import Client
from twilio.base.exceptions import TwilioRestException

MY_HOST=config('DB_HOST')
MY_DB=config('DB_DB')
MY_USER=config('DB_USER')
MY_PASSWORD=config('DB_PASSWORD')
TWILIO_SID=config('TWILIO_ACCOUNT_SID')
TWILIO_TOKEN=config('TWILIO_ACCOUNT_TOKEN')
TWILIO_MS=config('TWILIO_MS')
HTTP_CALLBACK=config('HTTP_CALLBACK')
CONTENT_SID = config('CONTENT_SID')
BQ_PROJECT=config('BQ_PROJECT')
BQ_DATASET=config('BQ_DATASET')

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins = ["*"],
    allow_credentials = True,
    allow_methods = ["*"],
    allow_headers = ["*"]
)

################################################################################
#                                                                              #
#                                  Miscelaneos                                 #
#                                                                              #
################################################################################
def get_connection() -> mysql.connector.connection.MySQLConnectionAbstract:
    conn = mysql.connector.connect(host=MY_HOST, db=MY_DB, user=MY_USER, password=MY_PASSWORD)
    return conn


################################################################################
#                                                                              #
#                                    Modelos                                   #
#                                                                              #
################################################################################
class NewAlerta(BaseModel):
    hash_a: str
    texto: str
    aprobada: int
    channel: str

class Alerta(BaseModel):
    hash_a: Optional[str] = None
    texto: Optional[str] = None
    aprobada: Optional[int] = None
    modificada: Union[datetime | None] = None
    sent: Union[datetime | None] = None
    status: Optional[str] = None
    twilio_sid: Optional[str] = None
    channel: Optional[str] = None

class Sendable(BaseModel):
    id: int

class Config(BaseModel):
    tag: str
    value: str
    channel: str
    modified: Union[datetime | None] = None

class Regla(BaseModel):
    regla: Union[str|None] = None
    activa: bool = False
    datasource: str
    dataset:str = BQ_DATASET

class NewRegla(BaseModel):
    regla: str
    activa: bool = False
    datasource: str
    dataset: str = BQ_DATASET

class StructSendable(BaseModel):
    p1: str
    p2: str
    p3: str
    p4: str
    p5: str
    p6: str
    to: str

################################################################################
#                                                                              #
#                                   Alertas                                    #
#                                                                              #
################################################################################

@app.post("/alertas")
async def crear_alerta(a: NewAlerta):
    """
    Crear un nuevo registro de alerta
    Son necesarios los campos: hash_a, texto, aprobada
    """
    sql = "INSERT INTO alertas (hash_a, texto, aprobada, channel) VALUES (%s, %s, %s, %s);"
    params = (a.hash_a, a.texto, a.aprobada, a.channel)
    conn = get_connection()
    data = dict(a)
    with conn.cursor() as cursor:
        try:
            cursor.execute(sql, params)
            conn.commit()
            data["id"] = cursor.lastrowid
        except Exception as e:
            print(e)
            raise HTTPException(status_code=400, detail=str(e))
    return {"success": True, "msg":"Created successfully", "data": data}, 201

@app.get('/alertas')
async def listar_alertas(twilio_sid:str=None, limit:int=10, offset:int=0, status:str=None, hash:str=None):
    """
    Listar alertas
    """
    conn = get_connection()
    sql = "SELECT * FROM alertas WHERE 1=1"
    params = []
    if twilio_sid is not None:
        sql += " AND twilio_sid =%s"
        params.append(twilio_sid)
    if status is not None:
        sql += " AND status =%s"
        params.append(status)
    if hash is not None:
        sql += " AND hash_a =%s"
        params.append(hash)
    sql += " ORDER BY id DESC LIMIT %s OFFSET %s "
    params.extend([limit, offset])
    params = tuple(params)
    with conn.cursor(dictionary=True) as cursor:
        cursor.execute(sql, params)
        results = cursor.fetchall()
    if results is None:
        return []
    return results

################################################################################
#                                                                              #
#                              Alertas especificas                             #
#                                                                              #
################################################################################
@app.put("/alertas/{id}")
async def update_alerta(id:int, a:Alerta):
    """
    Actualizar una alerta
    """
    #Armamos consulta validando campos presentes
    data = dict(a)
    params = []
    a.modificada = datetime.now()
    sql = "UPDATE alertas SET "
    for key in data:
        if data[key]:
            sql += f" {key} = %s, "
            params.append(data[key])
    sql = sql[:-2]
    sql += " WHERE id = %s"
    params.append(id)
    params = tuple(params)
    #Execute the query
    conn = get_connection()
    with conn.cursor() as cursor:
        try:
            cursor.execute(sql, params)
            conn.commit()
        except Exception as e:
            print(e)
            return {"success": False, "message": str(e)}, 400
    return {"success": True, "message": f"Modified {id}"}, 200

@app.get('/alertas/{id}')
async def get_alerta(id:int):
    """
    Recuperar una alerta
    """
    sql = "SELECT * FROM alertas WHERE id = %s"
    params = (id,)
    conn = get_connection()
    with conn.cursor(dictionary=True) as cursor:
        cursor.execute(sql, params)
        result = cursor.fetchone()
    if result is None:
        raise HTTPException(404, detail=f"Alert not found: {id}")
    return result, 200

################################################################################
#                                                                              #
#                                    Config                                    #
#                                                                              #
################################################################################
@app.get("/config")
async def listar_config(tag:str=None,channel:str=None):
    conn = get_connection()
    sql = "SELECT * FROM config WHERE 1=1"
    params = []
    if tag is not None:
        params.append(tag)
        sql += " AND tag = %s"
    if channel is not None:
        params.append(channel)
        sql += " AND channel = %s"
    params = tuple(params)
    with conn.cursor(dictionary=True) as cursor:
        cursor.execute(sql, params)
        rows = cursor.fetchall()
    if rows is None:
        return []
    return rows

@app.put("/config/{id}")
async def update_config(id: int, config: Config):
    """
    Actualizar configuracion
    """
    config.modified = datetime.now()
    data = dict(config)
    sql = "UPDATE config SET "
    params = []
    for key in data:
        if data[key]:
            sql += f" {key} = %s, "
            params.append(data[key])
    sql = sql[:-2]
    sql += " WHERE id = %s"
    params.append(id)
    params = tuple(params)
    #Query
    conn = get_connection()
    with conn.cursor() as cursor:
        try:
            cursor.execute(sql, params)
            conn.commit()
        except Exception as e:
            print(e)
            return {"success": False, "message": str(e)}, 400
    return {"success": True, "message": f"Modified {id}"}, 200

@app.post("/config")
async def create_config(config: Config):
    """
    Create a new configuration pair
    """
    config.modified = datetime.now()
    sql = "INSERT INTO config (tag, value, modified) VALUES (%s, %s, %s)"
    params = (config.tag, config.value, config.modified)
    conn = get_connection()
    with conn.cursor() as cursor:
        try:
            cursor.execute(sql, params)
            conn.commit()
            id_ = cursor.lastrowid
        except Exception as e:
            print(e)
            raise HTTPException(400, {"success": False, "message": str(e)})
    return {"success": True, "message": "Creado", "id": id_}

@app.delete("/config/{id}")
async def delete_config(id:int):
    """
    Borrar par de configuracion
    """
    sql = "DELETE FROM config WHERE id = %s"
    conn = get_connection()
    with conn.cursor() as cursor:
        try:
            cursor.execute(sql, (id,))
            conn.commit()
        except Exception as e:
            print(e)
            raise HTTPException(400, {"success": False, "message": str(e)})
    return {"success": True, "message": f"Deleted {id}"}

################################################################################
#                                                                              #
#                                    Reglas                                    #
#                                                                              #
################################################################################
@app.get('/reglas')
async def list_rules():
    """
    Listado de reglas
    """
    sql = "SELECT * FROM reglas WHERE 1=1"
    conn = get_connection()
    with conn.cursor(dictionary=True) as cursor:
        try:
            cursor.execute(sql)
            rows = cursor.fetchall()
        except Exception as e:
            print(e)
            raise HTTPException(400, {"success": False, "message": str(e)})
    return rows

@app.get("/reglas/{id}")
async def retrieve_rule(id:int):
    """
    Retrieves a rule
    """
    sql = "SELECT * FROM reglas WHERE id = %s"
    params = (id,)
    conn = get_connection()
    with conn.cursor(dictionary=True) as cursor:
        try:
            cursor.execute(sql, params)
            row = cursor.fetchone()
        except Exception as e:
            print(e)
            raise HTTPException(400, {"success": False, "message": str(e)})
    if row is None:
        raise HTTPException(404, {"success": False, "message": f"Not found {id}"})
    return row

@app.put("/reglas/{id}")
async def update_regla(id: int, r:Regla):
    """
    Actualizar regla
    """
    if not r.regla:
        raise HTTPException(422, {"success": False, "message": "Regla vacia"})
    sql = "UPDATE reglas SET regla=%s, activa = %s, datasource = %s, dataset = %s, modificada = %s WHERE id=%s"
    params = (r.regla, r.activa, r.datasource, r.dataset, datetime.now(), id)
    conn = get_connection()
    with conn.cursor() as c:
        try:
            c.execute(sql, params)
            conn.commit()
        except Exception as e:
            print(e)
            raise HTTPException(400, {"success": False, "message": str(e) })
    return {"success": True, "message": "Successfully updated", "id": id}

@app.post("/reglas")
async def create_regla(r:NewRegla):
    """"
    Crear una nueva regla
    """
    sql = "INSERT INTO reglas (regla, activa, datasource, dataset, modificada, creada) VALUES (%s, %s, %s, %s, %s, %s);"
    now = datetime.now()
    params = (r.regla, r.activa, r.datasource, r.dataset, now, now)
    conn = get_connection()
    with conn.cursor() as cursor:
        try:
            cursor.execute(sql, params)
            conn.commit()
            id_ = cursor.lastrowid
        except Exception as e:
            print(e)
            raise HTTPException(429, {"success": False, "message": str(e)})
    return {"success": True, "message":"Created successfully", "id": id_}


################################################################################
#                                                                              #
#                                  Miscelanea                                  #
#                                                                              #
################################################################################
from db_funcs import get_alert_from_id, get_from, get_to
@app.post("/send")
async def send(s:Sendable):
    alert = get_alert_from_id(s.id)
    if alert is None:
        raise HTTPException(404, f"Alert not found: {s.twilio_sid}")
    channel = alert['channel']
    from_ = get_from(channel)
    if from_ is None:
        from_ = get_from('main')
        if from_ is None:
            raise HTTPException(500, "Config not found: from_")
    to = get_to(channel)
    if to is None:
        raise HTTPException(500, "Config not found: to")
    try:
        client = Client(TWILIO_SID, TWILIO_TOKEN)
        for destinatario in to:
            message = client.messages.create(
                from_=from_,
                to=destinatario,
                content_sid=CONTENT_SID,
                content_variables=alert["texto"],
                status_callback=HTTP_CALLBACK
            )
            sid = message.sid
    except TwilioRestException as e:
        print("Error sending message")
        raise HTTPException(400, str(e))
    return sid

@app.post('/alertas/send')
def alert_send(s:StructSendable):
    """
    Envio estructurado de alertas
    """
    var_d = {
        "1": s.p1,
        "2": s.p2,
        "3": s.p3,
        "4": s.p4,
        "5": s.p5,
        "6": s.p6,
    }
    var_d = json.dumps(var_d)
    try:
        client = Client(TWILIO_SID, TWILIO_TOKEN)
        message = client.messages.create(
            from_ = TWILIO_MS,
            to = s.to,
            content_sid = CONTENT_SID,
            content_variables = var_d,
            status_callback=HTTP_CALLBACK
        )
        sid = message.sid
    except TwilioRestException as e:
        print("Error sending message")
        raise HTTPException(400, str(e))
    return sid

from db_funcs.bq import get_tables_from_dataset, get_fields_from_table

@app.get("/tables")
async def get_tables(dataset:str=BQ_DATASET):
    tables = get_tables_from_dataset(BQ_PROJECT, dataset)
    return tables

@app.get("/fields")
async def get_fields(table:str, dataset:str=BQ_DATASET):
    fields = get_fields_from_table(BQ_PROJECT, dataset, table)
    return fields

@app.get("/reports")
def report_alerts(from_date:str, to_date:str):
    """
    Create a list of sent alerts from from_date to to_date
    """
    sql = "SELECT * FROM alertas WHERE sent>=%s AND sent<=%s"
    params = (from_date, to_date)
    conn = get_connection()
    with conn.cursor(dictionary=True) as cursor:
        try:
            cursor.execute(sql, params)
            results = cursor.fetchall()
        except Exception as e:
            print(e)
            raise HTTPException(status_code=400, detail=str(e))
    if results is None:
        return []
    return results
