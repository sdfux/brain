import mysql.connector

from typing import Union
from decouple import config

MY_HOST=config('DB_HOST')
MY_DB=config('DB_DB')
MY_USER=config('DB_USER')
MY_PASSWORD=config('DB_PASSWORD')

def get_connection() -> mysql.connector.connection.MySQLConnectionAbstract:
    conn = mysql.connector.connect(host=MY_HOST, db=MY_DB, user=MY_USER, password=MY_PASSWORD)
    return conn

def get_alert_from_id(id:int) -> Union[dict| None]:
    """
    Get alert from given id
    """
    conn = get_connection()
    sql = "SELECT * FROM alertas WHERE id = %s"
    params = (id,)
    with conn.cursor(dictionary=True) as cursor:
        try:
            cursor.execute(sql, params)
            row = cursor.fetchone()
        except Exception as e:
            print(e)
            return None
    conn.close()
    return row

def get_from(channel:str) -> Union[str | None]:
    """
    Get a from tag for given channel
    """
    conn = get_connection()
    sql = "SELECT value FROM config WHERE tag='from_' AND channel= %s"
    params = (channel,)
    with conn.cursor(dictionary=True) as cursor:
        try:
            cursor.execute(sql, params)
            row = cursor.fetchone()
            if row is None:
                return None
        except Exception as e:
            print(e)
            return None
    conn.close()
    return row["value"]

def get_to(channel:str) -> Union[list[str] | None]:
    """
    Get a list of to tags for given channel
    """
    conn = get_connection()
    sql = "SELECT value FROM config WHERE tag='to' AND channel = %s"
    params = (channel,)
    with conn.cursor(dictionary=True) as cursor:
        try:
            cursor.execute(sql, params)
            rows = cursor.fetchall()
        except Exception as e:
            print(e)
            return None
    conn.close()
    return  [ i["value"] for i in rows ]
