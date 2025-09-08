import functions_framework
import json
import mysql.connector

from cloudevents.http import CloudEvent
from concurrent import futures
from google.cloud import pubsub_v1
from decouple import config

PROJECT_ID = config("PROJECT_ID")
TOPIC_ID = config("TOPIC_ID")
MY_HOST=config("MY_HOST")
MY_DB=config("MY_DB")
MY_USER=config("MY_USER")
MY_PASSWORD=config("MY_PASSWORD")

@functions_framework.cloud_event
def wakeup_report(cloud_event:CloudEvent):
    """
    Recuperacion de reglas
    """
    #Recuperamos reglas de la base de datos
    results = get_active_rules()
    print(results)
    rules = json.dumps(results)
    print(rules)
    #Las metemos en un mensaje de pubsub
    publisher = pubsub_v1.PublisherClient()
    topic_path = publisher.topic_path(PROJECT_ID, TOPIC_ID)
    publish_future:futures.Future = publisher.publish(topic_path, rules.encode('utf8'))
    publish_future.result()

def get_connection(host:str, db:str, user:str, password:str) -> mysql.connector.connection.MySQLConnectionAbstract:
    """
    Establece una conexion a mysql
    """
    conn = mysql.connector.connect(
        host=host, db=db, user=user, password=password
    )
    return conn

def get_active_rules() -> list:
    """
    Obtiene la lista de reglas activas
    """
    conn = get_connection(MY_HOST, MY_DB, MY_USER, MY_PASSWORD)
    sql = "SELECT id FROM reglas WHERE activa;"
    with conn.cursor(dictionary=True) as c:
        c.execute(sql)
        rows = c.fetchall()
    result = []
    if rows is None:
        return result
    for row in rows:
        result.append(row["id"])
    return result