import unittest

from REngine import Operators

class TestOperators(unittest.TestCase):
    def testGTE(self):
        #Arrange
        data = [
            (5, 4),
            (5, 5),
            ('cinc', 'abad'),
            ('cinc', 'abaco'),
        ]
        false_data = [
            (4, 5),
            ('abad', 'cinc'),
            ('abaco', 'cinc'),
        ]
        #Act & Assert
        for a, b in data:
            result = Operators.gte(a, b)
            self.assertTrue(result)
        for a, b in false_data:
            result = Operators.gte(a, b)
            self.assertFalse(result)

    def testLTE(self):
        #Arrange
        true_data = [
            (4, 5),
            (5, 5),
            ('abad', 'cinc'),
            ('abaco', 'cinc'),
        ]
        false_data = [
            (5, 4),
            ('cinc', 'abad'),
            ('cinc', 'abaco'),
        ]
        #Act & Assert
        for a, b in true_data:
            result = Operators.lte(a, b)
            self.assertTrue(result)
        for a, b in false_data:
            result = Operators.lte(a, b)
            self.assertFalse(result)

    def test_equals(self):
        #Arrange
        true_data = [
            (5, 5),
            (6.0, 6),
            ('abad', 'abad'),
            ('5', '5'),
        ]
        false_data = [
            (5, 6),
            ('cinc', 'abad'),
            ('5', 5),
        ]
        #Act & Assert
        for a, b in true_data:
            result = Operators.equals(a, b)
            self.assertTrue(result)
        for a, b in false_data:
            result = Operators.equals(a, b)
            self.assertFalse(result)

    def test_not_equals(self):
        #Arrange
        true_data = [
            (5, 6),
            ('cinc', 'abad'),
            ('5', 5),
        ]
        false_data = [
            (5, 5),
            (6.0, 6),
            ('abad', 'abad'),
            ('5', '5'),
        ]
        #Act & assert
        for a, b in true_data:
            result = Operators.neq(a, b)
            self.assertTrue(result)
        for a, b in false_data:
            result = Operators.neq(a, b)
            self.assertFalse(result)

    def test_contains(self):
        #Arrange
        true_data = [
            ('bateria', 'bat'),
            ('sabat', 'bat'),
            ('sabatino', 'bat'),
        ]
        false_data =[
            ('bateria', 'hola'),
            ('sala', 'hola'),
            ('karma', 'hola'),
        ]
        #Act & assert
        for a, b in true_data:
            result = Operators.contains(a, b)
            self.assertTrue(result)
        for a, b in false_data:
            result = Operators.contains(a, b)
            self.assertFalse(result)

    def test_startswith(self):
        #Arrange
        true_data = [
            ('bateria', 'bat'),
            ('carreta', 'carr'),
            ('zetta', 'z'),
        ]
        false_data = [
            ('sabatino', 'bat'),
        ]
        pass
        #Act & assert
        for a, b in true_data:
            result = Operators.startsWith(a, b)
            self.assertTrue(result)
        for a, b in false_data:
            result = Operators.startsWith(a, b)
            self.assertFalse(result)

    def test_regex_operator(self):
        #Arrange
        true_data = [
            ('hola', 'ol'),
            ('hola mundo', '^hol'),
            ('hola mundo', 'undo$'),
            ('12:00', '[0-9]{2}:[0-9]{2}'),
        ]
        false_data = [
            ('hola', '^ol'),
        ]
        #Act & assert
        for a, b in true_data:
            result = Operators.regex(a, b)
            self.assertTrue(result)
        for a, b in false_data:
            result = Operators.regex(a,b)
            self.assertFalse(result)

    def test_icontains(self):
        #Arrange
        true_data = [
            ('Bateria', 'bat'),
            ('ConstanTino', 'tino'),
            ('MultVariant', 'var'),
        ]
        false_data = [
            ('Bateria', 'bata'),
            ('ConstanTino', 'atino'),
            ('MultVariant', 'ivar'),
        ]
        #Act & Assert
        for a, b in true_data:
            result = Operators.icontains(a,b)
            self.assertTrue(result)
        for a, b in false_data:
            result = Operators.icontains(a,b)
            self.assertFalse(result)

    def test_is_true(self):
        #Arrange
        true_data = [
            (1, 1),
            (True, True),
            (True, 'True'),
            (True, 1),
            (True, '1'),
        ]
        false_data = [
            (1, 0),
            (True, False),
            (True, 'False'),
            (True, 0),
            (True, '0'),
        ]
        #Act & Assert
        for a, b in true_data:
            result = Operators.is_true(a, b)
            self.assertTrue(result)
        for a, b in false_data:
            result = Operators.is_true(a, b)
            self.assertFalse(result)