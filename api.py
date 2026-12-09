import requests
from config import config


def make_request(url, method, timeout=10, session=None, **kwargs):
    client = session if session is not None else requests
    
    return client.request(method, url, timeout=timeout, **kwargs)