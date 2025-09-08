import unittest

from REngine import REngine, Rule, REOperatorNonExistentException, REActionNotDefinedException

class TestREngine(unittest.TestCase):
    def setUp(self):
        name = "Regla de prueba"
        conditions = [
            {
                "field": "complejidad_ciclomatica",
                "operator": "gte",
                "parameter": 10,
            },
        ]
        actions = [
            {
                "action": "log_data",
                "parameter": 10,
            }
        ]
        self.rule = Rule(name,conditions, actions, True)

    def testShouldFire(self):
        #Arrange
        rule = self.rule
        data = {
            "complejidad_ciclomatica": 12,
        }
        #Act
        result = REngine.evaluate_rule(rule, data)
        #Assert
        self.assertTrue(result)

    def testMultShouldFire(self):
        #Arrange
        name = "Regla de prueba"
        conditions = [
            {
                "field": "complejidad_ciclomatica",
                "operator": "gte",
                "parameter": 10,
            },
            {
                "field": "crap_index",
                "operator": "lte",
                "parameter": 100,
            }
        ]
        actions = [
            {
                "action": "log_data",
                "parameter": 10,
            }
        ]
        rule = Rule(name, conditions,actions, True)
        data = {
            "complejidad_ciclomatica": 15,
            "crap_index" : 99,
        }
        #Act
        result = REngine.evaluate_rule(rule, data)
        #Assert
        self.assertTrue(result)

    def testSingleShouldNotFire(self):
        #Arrange
        rule = self.rule
        data = {
            "complejidad_ciclomatica": 9
        }
        #Act
        result = REngine.evaluate_rule(rule, data)
        #Assert
        self.assertFalse(result)

    def testMultShouldNotFire(self):
        #Arrange
        rule = self.rule
        rule.conditions.append(
            {
                "field": "crap_index",
                "operator": "lte",
                "parameter": 100,
            }
        )
        data = [
            {
                "complejidad_ciclomatica": 9,
                "crap_index": 99,
            },
            {
                "complejidad_ciclomatica": 15,
                "crap_index": 101,
            },
            {
                "complejidad_ciclomatica": 5,
                "crap_index": 101,
            },
        ]
        #Act & Assert
        for datum in data:
            result = REngine.evaluate_rule(rule, datum)
            self.assertFalse(result)

    def test_bad_operator(self):
        #Arrange
        rule = self.rule
        rule.conditions.append(
            {
                "field": "complejidad_ciclomatica",
                "operator": "non_existent__",
                "parameter": 100,
            }
        )
        data = {
            'complejidad_ciclomatica': 10,
        }
        #Act & Assert
        with self.assertRaises(REOperatorNonExistentException) as e:
            result = REngine.evaluate_rule(rule, data)

    def test_execute_action(self):
        #Arrange
        data = {
            'datos': 'De prueba',
        }
        parameter = "parametro de prueba"
        #Act
        result = REngine.execute_action('log_data', data, parameter)
        #Assert
        self.assertTrue(result)

    def test_non_existent_action(self):
        #Arrange
        data = {
            "complejidad_ciclomatica": 15,
        }
        #Act & Assert
        with self.assertRaises(REActionNotDefinedException) as e:
            result = REngine.execute_action("non_existent__", data, 10)

    def test_process_rules(self):
        #Arrange
        rule = self.rule
        data = {
            "complejidad_ciclomatica": 15,
        }
        #Act
        result = REngine.process_rules([rule], data)
        #Assert
        self.assertIsInstance(result, dict)
        results = result[rule.name]
        self.assertIsInstance(results, dict)
        self.assertEqual(len(results), 1)
        self.assertTrue(results['log_data'])

    def test_process_invalid_rules(self):
        #Arrange
        rule = self.rule
        rule.valid = False
        data = {
            "complejidad_ciclomatica": 15,
        }
        #Act
        result = REngine.process_rules([rule], data)
        #Assert
        self.assertIsInstance(result, dict)
        results = result[rule.name]
        self.assertIsInstance(results, dict)
        self.assertEqual(len(results), 1)
        self.assertIsNone(results['log_data'])

    def test_process_not_fire_rules(self):
        #Arrange
        rule = self.rule
        data = {
            "complejidad_ciclomatica": 5,
        }
        #Act
        result = REngine.process_rules([rule], data)
        print(result)
        #Assert
        self.assertIsInstance(result, dict)
        results = result[rule.name]
        self.assertIsInstance(results, dict)
        self.assertEqual(len(results), 0)

    def test_process_rule_non_existent_operator(self):
        #Arrrange
        rule = self.rule
        rule.conditions = [
            {
                "field": "complejidad_ciclomatica",
                "operator": "non_existent__",
                "parameter": 10,
            }
        ]
        data = {
            "complejidad_ciclomatica": 10,
        }
        #Act
        result = REngine.process_rules([rule], data)
        #Assert
        self.assertIsInstance(result,dict)
        self.assertEqual(len(result),0)

    def test_process_rule_action_non_existent(self):
        #Arrange
        rule = self.rule
        rule.actions = [
            {
                "action": "non_existent__",
                "parameter": 10,
            }
        ]
        data = {
            "complejidad_ciclomatica":10,
        }
        #Act
        result = REngine.process_rules([rule], data)
        #Assert
        self.assertIsInstance(result, dict)
        self.assertIn("Regla de prueba", result)
        self.assertIsNone(result["Regla de prueba"]["non_existent__"])