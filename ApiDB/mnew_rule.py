import mysql.connector
import json

from decouple import config

DATABASE_URL=config("DATABASE_URL")
HOST=config('DB_HOST', 'localhost')
DB=config('DB_DB')
USER=config('DB_USER')
PASSWORD=config('DB_PASSWORD')

conn = mysql.connector.connect(
        host=HOST,
        user=USER,
        database=DB,
        password=PASSWORD
)
rule= {
    "name": "Reporte a pubsub",
    "conditions": [
        {
            "field": "tonality",
            "operator": "report",
            "parameter": 1,
        },
    ],
    "actions": [
        {
            "action": "write_to_pubsub",
            "parameter":{
                "proyecto":"proyecto-bq-393816",
                "topic": "canal_alertas",
                "texto": "Alerta detonada",
                "aprobada": True,
            }
        },
    ]
}

rule = json.dumps(rule)
print(rule)

sql = "INSERT INTO reglas (regla, activa) VALUES (%s, 1);"
params = (rule,)
cursor = conn.cursor()
cursor.execute(sql, params)
conn.commit()
cursor.close()

rule= {
    "name": "Alerta a pubsub",
    "conditions": [
        {
            "field": "tonality",
            "operator": "gte",
            "parameter": 10,
        },
    ],
    "actions": [
        {
            "action": "write_to_pubsub",
            "parameter":{
                "proyecto":"proyecto-bq-393816",
                "topic": "canal_alertas",
                "texto": "Alerta detonada",
                "aprobada": True,
            }
        },
    ]
}

rule = json.dumps(rule)
print(rule)

sql = "INSERT INTO reglas (regla, activa) VALUES (%s, 1);"
params = (rule,)
cursor = conn.cursor()
cursor.execute(sql, params)
conn.commit()
cursor.close()
