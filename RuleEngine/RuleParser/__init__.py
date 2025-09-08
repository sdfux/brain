import abc

from dataclasses import dataclass

@dataclass
class Rule:
    name:str
    conditions:list[dict]
    actions:list[dict]
    valid: bool

class IRuleParser(abc.ABC):
    """
    Mecanismo para analizar gramaticalmente una regla

    Args:
        unparsed_rule: String Regla sin analizar
    
    Returns:
        dict: Diccionario representando regla
    """
    @staticmethod
    def parse_rule(unparsed_rule:str)->Rule:
        raise NotImplementedError
    
    @staticmethod
    def parse_rules(unparsed_rules:list)->list[Rule]:
        raise NotImplementedError

    @staticmethod
    def _validate_rule(rule: dict, props:list[str])->bool:
        valid = True
        for prop in props:
            if not prop in rule:
                valid = False
        return valid