import base64
import REngine
import functions_framework
import json
import requests
import mysql.connector

from cloudevents.http import CloudEvent
from decouple import config
from google.cloud import bigquery
from TimeTools import TimeTools
from RuleParser.JSONRuleParser import JSONRuleParser
from datetime import datetime

use_cache = False

#API_URL = config('API_URL')
PROJECT_ID = config('PROJECT_ID')
DATASET_ID = config('DATASET_ID')
TABLE_ID = config('TABLE_ID')
MY_HOST = config('MY_HOST')
MY_DB = config('MY_DB')
MY_USER = config('MY_USER')
MY_PASSWORD = config('MY_PASSWORD')
HOURS_AGO = config("HOURS_AGO", cast=int, default=36)

@functions_framework.cloud_event
def evaluate_rules(cloud_event:CloudEvent):
    #Extraer id del mensaje
    ids = cloud_event.data["message"]["data"]
    ids = base64.b64decode(ids).decode("utf-8")
    ids = json.loads(ids)
    #Retrieve rules from the database
    rules = recover_rules(ids)
    ruleset = [ r["regla"] for r in rules]
    ruleset = JSONRuleParser.parse_rules(ruleset)
    print(ruleset)
    #Extract data from BQ
    #data = extract_data()
    #Process each element on the ruleset
    results = []
    one_hour_ago = TimeTools.get_an_hour_ago()
    now = TimeTools.get_now()
    print("Time: ", now, one_hour_ago)
    for rule in rules:
        date_field = "fullDate" if rule["dataset"] == DATASET_ID else "TIMESTAMP(fecha)"
        data = extract_data(rule["datasource"], rule["dataset"], now, one_hour_ago, date_field)
        #manuales = extract_manuals(now)
        use_cache = True
        for datum in data:
            cd = dict(datum)
            for key in cd.keys():
                cd[key] = str(cd[key])
            result = REngine.REngine.process_rules(ruleset, cd)
            results.append(result)
        """
        print(f"Resultados naturales: {len(results)}")
        m_i = 0
        for datum in manuales:
            cd = dict(datum)
            for key in cd.keys():
                cd[key] = str(cd[key])
            result = REngine.REngine.process_rules(ruleset, cd)
            results.append(result)
            m_i += 1
        print(f"Recuperados {m_i} resultados manuales")
        print(f"Resultados naturales+manuales: {len(results)}")
        """
    #return dictionary of result
    use_cache = False
    print(f"Retrieved results: {len(results)}")
    return results

def extract_manuals(now:datetime):
    """
    Extract manual alerts
    """
    hours_ago = TimeTools.get_hours_ago(now, HOURS_AGO)
    sql = f"""SELECT *
    FROM {DATASET_ID}.{TABLE_ID}
    WHERE fullDate BETWEEN TIMESTAMP('{hours_ago}') AND TIMESTAMP('{now}')
    AND tag LIKE '%_MANUALES%'
    """
    print(sql)
    client = bigquery.Client(project=PROJECT_ID)
    results = client.query(sql)
    return results

def extract_data(datasource:str, dataset:str, now:datetime, one_hour_ago:datetime, date_field:str):
    """
    Extraer datos de BQ
    """
    #sql = f"""SELECT title, description, source, sourceUrl, topic, tonality, tag
    sql = f"""SELECT *
    FROM {dataset}.{datasource}
    WHERE {date_field} BETWEEN TIMESTAMP('{one_hour_ago}') AND TIMESTAMP('{now}')
    """
    #sql = f"""SELECT topic, tonality, count(tonality) as conteo FROM {DATASET_ID}.{TABLE_ID}
    #WHERE TIMESTAMP_TRUNC(fullDate, DAY) = TIMESTAMP_TRUNC('{time}', DAY) AND fullDate >= '{time}'
    #GROUP BY topic, tonality"""
    #AND title IS NOT NULL
    #AND description IS NOT NULL
    print("Consultando ...")
    print(sql)
    client = bigquery.Client(project=PROJECT_ID)
    #Deshabiltamos cache
    job_config = bigquery.QueryJobConfig(use_query_cache=use_cache)
    query_job = client.query(sql, job_config=job_config)
    results = query_job.result()
    return results

def recover_rules(ids:list[int]) -> list:
    """
    Recuperar reglas desde la DB
    """
    ruleset = []
    conn = mysql.connector.connect(
        host=MY_HOST, db=MY_DB,user=MY_USER, passwd=MY_PASSWORD
    )
    list_ids = ", ".join([str(i) for i in ids])
    sql = f"SELECT * FROM reglas WHERE id in ({list_ids})"
    with conn.cursor(dictionary=True) as cursor:
        cursor.execute(sql)
        ruleset = cursor.fetchall()
    if ruleset is None:
        return []
    return ruleset
