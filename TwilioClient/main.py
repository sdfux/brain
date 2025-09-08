import requests
import Config
import functions_framework
import base64
import json
import hashlib

from twilio.rest import Client
from twilio.base.exceptions import TwilioRestException
from cloudevents.http import CloudEvent
from datetime import datetime
from bs4 import BeautifulSoup

import redisL

@functions_framework.cloud_event
def send_twilio_whatsapp(event: CloudEvent):
    """
    Enviar mensaje a whatsapp via twilio
    """
    #Recuperar alertas
    payload = event.data["message"]["data"]
    payload = base64.b64decode(payload).decode("utf-8")
    alerta = json.loads(payload)
    #Por default, no viene aprobada, pero si trae el dato, lo tomamos
    aprobada = alerta["aprobada"] if "aprobada" in alerta else 0
    channel = alerta["channel"]
    hashable = exclude_keys(alerta)
    #Parse HTML
    try:
        soup = BeautifulSoup(alerta['data']['description'], "html.parser")
        description = soup.get_text().replace("\n", " ")
    except KeyError as e:
        description = ''
    alerta['data']['description'] = description
    print(f"Cooked alert: {hashable}")
    hashable = json.dumps(hashable, sort_keys=True)
    alert_hash = hashlib.sha256(hashable.encode("utf-8")).hexdigest()
    print(f"Alert hash: {alert_hash}")
    #Checo si se esta procesando
    if redisL.exists(alert_hash):
        print(f"alerta {alert_hash} ya se esta procesando")
        return alert_hash
    #Bloqueamos el hash
    if not redisL.set_key(alert_hash):
        print(f"Could not lock alert {alert_hash} => {alerta}")
        return False
    #Si la alerta no viene completa, la regresamos
    if "sourceUrl" not in alerta["data"] or "source" not in alerta["data"]:
        print("Alerta incompleta. No se envia")
        return alerta
    msg_params = [ param.strip() for param in alerta["msg"].split("-")]
    title = alerta["data"]["title"].replace("\n", " ")
    msg_vars = {
        "1": msg_params[0],
        "2": msg_params[1],
        "3": title,
        "4": description,
        "5": alerta["data"].get('source', 'No source'),
        "6": alerta["data"].get('sourceUrl', 'No source url'),
    }
    content = json.dumps(msg_vars)
    #Retrieve to
    to_s = get_to(channel)
    from_= get_from(channel)["value"]
    new_alert = {
        "hash_a": alert_hash,
        "texto": content,
        "aprobada": aprobada,
        "channel": channel,
    }
    #Si no existe la alerta, la guardamos en la base de datos
    alerts_in_db = get_alert_by_hash(alert_hash)
    if len(alerts_in_db) < 1:
        print("No hay alerta previa, guardamos")
        #Guardar alertas en base de datos
        new_alert = save_alert(new_alert)[0]
    else:
        print(f"Alerta guardada previamente. No guardamos: {alert_hash}")
        new_alert = alerts_in_db[0]
    #Si la alerta no viene aprobada, hemos terminado
    if not aprobada:
        print("Alerta no aprobada")
        return new_alert
    #Si la alerta ya ha sido enviada, terminamos
    if "status" in new_alert and  new_alert['status'] != 'Pendiente':
        print(f"Alerta ya ha sido enviada: {new_alert['status']}")
        return new_alert
    #Enviar alertas
    client = Client(Config.ACCOUNT_SID, Config.ACCOUNT_TOKEN)
    for to in [t["value"] for t in to_s]:
        try:
            message = client.messages.create(
            from_=from_,
            content_sid=Config.CONTENT_SID,
            content_variables=content,
            status_callback=Config.HTTP_CALLBACK,
            to=to
            )
            print(message.sid)
        except TwilioRestException as e:
            print(e)  #ToDo: Change this for something with logging instead
            return e
    #Despues de haber sido enviadas, cambiamos estado a "sent"
    req = {
        "twilio_sid": message.sid,
        "status": "sent",
        "sent": datetime.now().isoformat(),
        "modificada": datetime.now().isoformat(),
    }
    print(new_alert)
    try:
        response = update_alert(new_alert["data"]["id"], req)
    except KeyError as e:
        print(new_alert)
        print(e)
        return e
    print(response)
    return message

def exclude_keys(d:dict)->dict:
    """
    Exclude keys from a dictionary
    """
    # Key transformation
    if "Mensaje" in d["data"]:
        description = d["data"]["Mensaje"]
        del d["data"]["Mensaje"]
        d["data"]["description"] = description
    if "sourceUrl" not in d["data"] and "Link" in d["data"]:
        d["data"]["sourceUrl"] = d["data"]["Link"]
        del d["data"]["Link"]
    if "source" not in d["data"] and "SOURCE" in d["data"]:
        d["data"]["source"] = d["data"]["SOURCE"]
        del d["data"]["SOURCE"]
    if "timestamp" in d:
        del d["timestamp"]
    aprobadas = ["title", "description", "source", "sourceUrl"]
    keys = list(d["data"].keys())
    for key in keys:
        if key not in aprobadas:
            del d["data"][key]
    return d


def get_alert_by_hash(hash:str)->list:
    """
    Get an alert from its hash
    """
    url = Config.API_URL + f"/alertas?hash={hash}"
    response = requests.get(url)
    if response.status_code != 200:
        print(response.json())
        raise KeyError(f"Response status code: {response.status_code}")
    result = response.json()
    return result

def update_alert(id:int, payload:dict) ->dict:
    """"
    Actualizar alerta
    """
    url = Config.API_URL + f"/alertas/{id}"
    response = requests.put(url, json=payload)
    if response.status_code != 200:
        print(response.json())
        raise KeyError(f"Response status code: {response.status_code}")
    result = response.json()
    return result

def save_alert(alert:dict) ->dict:
    url = Config.API_URL + "/alertas"
    response = requests.post(url, json=alert)
    if response.status_code != 200:
        print(response.json())
        raise KeyError(f"Response status code: {response.status_code}")
    result = response.json()
    return result

def get_to(channel:str) -> list[dict]:
    url = Config.API_URL + '/config?tag=to&channel=' + channel
    response = requests.get(url)
    return response.json()

def get_from(channel:str) -> dict:
    url = Config.API_URL + '/config?tag=from_&channel=' + channel
    response = requests.get(url)
    data = response.json()
    if not data:
        raise ValueError("Could not retrieve configuration")
    return data[0]
