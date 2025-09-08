import re
import json

from RuleParser import Rule
from google.cloud import pubsub_v1
from concurrent import futures
from datetime import datetime

from decouple import config

PROJECT_ID= config('PROJECT_ID')
PUBSUB_TOPIC= config('PUBSUB_TOPIC')


class REOperatorNonExistentException(Exception):
    """
    Excepcion de operador no existente
    """
    def __init__(self, *args: object) -> None:
        super().__init__(*args)

class REActionNotDefinedException(Exception):
    """
    Excepcion de operador no existente
    """
    def __init__(self, *args: object) -> None:
        super().__init__(*args)

class Actions:
    """
    Acciones para las reglas
    """
    @staticmethod
    def write_to_pubsub(data:dict, parameters:dict):
        """
        Escribir alerta a pubsub
        """
        print(parameters)
        msg = parameters["texto"] if "texto" in parameters else ""
        channel = parameters["topic"] if "topic" in parameters else ""
        #Checamos aprobacion de la alerta
        aprobada = parameters["aprobada"] if "aprobada" in parameters else False
        data = dict(data)
        payload = {
            "msg": msg,
            "data": data,
            "timestamp": str(datetime.now()),
            "aprobada": aprobada,
            "channel": channel,
        }
        payload = json.dumps(payload)
        #Escribimos
        publisher = pubsub_v1.PublisherClient()
        topic_path = publisher.topic_path(PROJECT_ID, PUBSUB_TOPIC)
        f:futures.Future = publisher.publish(topic_path, payload.encode('utf-8'))
        return f.result()

    @staticmethod
    def log_data(data, parameters):
        """
        Loggeamos los datos recibidos
        """
        print("Logging data")
        print("Parameters:")
        print(parameters)
        print("Data:")
        print(data)
        return True

class Operators:
    @staticmethod
    def to_bool(a):
        if type(a) == type(True):
            return a
        if a == 'False' or a == '0':
            return False
        return bool(a)

    @staticmethod
    def is_true(a, b) -> bool:
        a = Operators.to_bool(a)
        b = Operators.to_bool(b)
        return a and b

    @staticmethod
    def gte(a, b)->bool:
        return a >= b

    @staticmethod
    def lte(a, b)->bool:
        return a <= b

    @staticmethod
    def equals(a, b)->bool:
        return a == b

    @staticmethod
    def neq(a, b)->bool:
        return a != b

    @staticmethod
    def contains(a:str, b:str)->bool:
        return  b in a

    @staticmethod
    def icontains(a:str, b:str)->bool:
        a = str(a).lower()
        b = str(b).lower()
        return b in a

    @staticmethod
    def startsWith(a:str, b:str)->bool:
        return a.startswith(b)

    @staticmethod
    def regex(a:str, b:str)->bool:
        return bool(re.search(b, a))

    @staticmethod
    def report(a:str, b:str)->bool:
        return True

class REngine:
    """
    Motor de reglas
    """
    _dm = {
        "gte": Operators.gte,
        "lte": Operators.lte,
        "equals": Operators.equals,
        "neq": Operators.neq,
        "contains": Operators.contains,
        "icontains": Operators.icontains,
        "startswith": Operators.startsWith,
        "regex": Operators.regex,
        "report": Operators.report,
        "is_true": Operators.is_true,
    }
    _actions ={
        "log_data": Actions.log_data,
        "write_to_pubsub": Actions.write_to_pubsub,
    }
    @staticmethod
    def evaluate_rule(rule:Rule, data:dict) -> bool:
        """
        Evaluar una regla contra un juego de datos

        Args:
            rule: dict Diccionario con la regla
            data: dict Juego de datos
        
        Returns:
            bool: True si la regla se cumple o False en caso contrario
        """
        result = True
        for condition in rule.conditions:
            field = data.get(condition["field"])
            operator = condition["operator"]
            parameter = condition["parameter"]
            if not operator in REngine._dm:
                raise REOperatorNonExistentException(f"No exist el operador {operator}")
            result = result and REngine._dm[operator](field, parameter)
        return result

    @staticmethod
    def execute_action(action:str, data:dict, parameters:str):
        if not action in REngine._actions:
            raise REActionNotDefinedException(f"La acción {action} no está definida")
        return REngine._actions[action](data, parameters)

    @staticmethod
    def process_rules(rules: list[Rule], data: dict):
        returnable = {}
        for rule in rules:
            results = {}
            try:
                triggered = REngine.evaluate_rule(rule, data)
            except REOperatorNonExistentException as e:
                print(f"Error operador no existente")
                print(e)
                continue
            if triggered:
                for action in rule.actions:
                    action_name = action["action"]
                    parameter = action["parameter"]
                    if not rule.valid:
                        #action_name = action_name + " invalid rule"
                        print(f"Invalid rule: {rule.name}")
                        r = None
                    else:
                        try:
                            r = REngine.execute_action(action_name, data, parameter)
                        except REActionNotDefinedException as e:
                            print(f"Action {action_name} not defined")
                            print(e)
                            r = None
                    results[action_name] = r
            returnable[rule.name] = results
        return {key: value for key, value in returnable.items() if value}
