import sqlite3
import json

from decouple import config

DATABASE_URL=config("DATABASE_URL")
conn = sqlite3.connect(DATABASE_URL)
rule= {
    "name": "Alerta a pubsub",
    "conditions": [
        {
            "field": "tonality",
            "operator": "equals",
            "parameter": 1,
        },
    ],
    "actions": [
        {
            "action": "write_to_pubsub",
            "parameter": "proyecto-bq-393816|canal_alertas|Alerta detonada",
        },
    ]
}

rule = json.dumps(rule)
print(rule)

sql = "INSERT INTO reglas (regla, activa) VALUES (?, 1);"
params = (rule,)
cursor = conn.cursor()
cursor.execute(sql, params)
conn.commit()
cursor.close()
