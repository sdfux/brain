import unittest

from RuleParser.JSONRuleParser import JSONRuleParser
from RuleParser import Rule

class TestJSONRuleParser(unittest.TestCase):
    def setUp(self):
        self.rule = """
{
    "name": "Customer discount",
    "conditions": [
        {
            "field": "customer_age",
            "operator": "gte",
            "parameter": 18
        },
        {
            "field": "total_purchase_amount",
            "operator": "gt",
            "parameter": 1000
        }
    ],
    "actions": [
        {
            "action": "apply_discount",
            "parameter": 10
        }
    ]
}
        """
        self.parsed_rule = JSONRuleParser.parse_rule(self.rule)
    def testParseRule(self):
        #Arrange
        rule = self.rule
        #Act
        parsed = JSONRuleParser.parse_rule(rule)
        #Assert
        self.assertIsInstance(parsed, Rule)
        self.assertIsInstance(parsed.name, str)
        self.assertIsInstance(parsed.conditions, list)
        self.assertIsInstance(parsed.actions, list)
        self.assertTrue(parsed.valid)

    def testMissingNameParseRule(self):
        #Arrange
        rule = """
{
    "conditions": [
        {
            "field": "customer_age",
            "operator": "gte",
            "parameter": 18
        },
        {
            "field": "total_purchase_amount",
            "operator": "gt",
            "parameter": 1000
        }
    ],
    "actions": [
        {
            "action": "apply_discount",
            "parameter": 10
        }
    ]
}
    """
       #Act
        parsed = JSONRuleParser.parse_rule(rule)
        #Assert
        self.assertFalse(parsed.valid)

    def testMissingConditionsParseRule(self):
        #Arrange
        rule = """
{
    "name": "Customer discount",
    "actions": [
        {
            "action": "apply_discount",
            "parameter": 10
        }
    ]
}
    """
       #Act
        parsed = JSONRuleParser.parse_rule(rule)
        #Assert
        self.assertFalse(parsed.valid)

    def testMissingActionsParseRule(self):
        #Arrange
        rule = """
{
    "name": "Customer discount",
    "conditions": [
        {
            "field": "customer_age",
            "operator": "gte",
            "parameter": 18
        },
        {
            "field": "total_purchase_amount",
            "operator": "gt",
            "parameter": 1000
        }
    ]
}
    """
       #Act
        parsed = JSONRuleParser.parse_rule(rule)
        #Assert
        self.assertFalse(parsed.valid)

    def testParseRules(self):
        #Arrange
        rules = [self.rule, self.rule, self.rule]
        #Act
        parsed = JSONRuleParser.parse_rules(rules)
        #Assert
        self.assertIsInstance(parsed, list)
        self.assertEqual(len(parsed), len(rules))