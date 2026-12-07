import requests
from config import config


def make_request(url, method, timeout=10, **kwargs):
    return requests.request(method, url, timeout=timeout, **kwargs)