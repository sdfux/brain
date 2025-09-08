import unittest

from REngine import Actions

class TestActions(unittest.TestCase):
    def test_log_data(self):
        #Arrange
        data = {
            'datos': 'Datos de prueba'
        }
        #Act
        result = Actions.log_data(data, "parametros")
        #Assert
        self.assertTrue(result)