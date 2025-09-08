import RuleParser
import json

class JSONRuleParser(RuleParser.IRuleParser):
    @staticmethod
    def parse_rule(unparsed_rule: str) -> RuleParser.Rule:
        parsed = json.loads(unparsed_rule)
        parsed['valid'] = JSONRuleParser._validate_rule(parsed, ['name', 'conditions', 'actions'])
        rule = RuleParser.Rule(parsed.get('name'), parsed.get('conditions'), parsed.get('actions'), parsed.get('valid'))
        return rule

    @staticmethod
    def parse_rules(unparsed_rules: list) -> list[RuleParser.Rule]:
        parsed = []
        for rule in unparsed_rules:
            parsed.append(JSONRuleParser.parse_rule(rule))
        return parsed