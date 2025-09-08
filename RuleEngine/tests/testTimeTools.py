import unittest
import datetime

from TimeTools import TimeTools

class TestTimeTools(unittest.TestCase):
    def test_an_hour_ago(self):
        #Arrange
        t = TimeTools.get_an_hour_ago()
        #Act
        print(t)
        #Assert
        self.assertIsInstance(t, datetime.datetime)

    def test_lowest_hour(self):
        #Arrange
        t = TimeTools.get_an_hour_ago()
        #Act
        t = TimeTools.get_lowest_hour(t)
        print(t)
        #Assert
        self.assertIsInstance(t, datetime.datetime)