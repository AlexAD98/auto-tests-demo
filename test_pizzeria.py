import time
import pytest


class TestPizzeria:

    @pytest.fixture(autouse=True)
    def setup(self, web_config):
        self.webdriver = web_config

    def test_open_page(self):
        time.sleep(10)
        self.webdriver.get('http://pizzeria.skillbox.cc/')
        time.sleep(10)
