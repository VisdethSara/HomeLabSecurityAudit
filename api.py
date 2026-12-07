import requests
from config import config


def make_request(url, method, **kwargs):
    return requests.request(method, url, **kwargs)