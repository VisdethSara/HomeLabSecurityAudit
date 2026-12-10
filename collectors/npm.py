
import requests

import api


def authenticate(url, identity, secret, verify_ssl):
    session = requests.Session()
    
    response = api.make_request(
        f"{url}/api/tokens",
        "POST",
        session=session,
        json={
            "identity": identity,
            "secret": secret
        },
        verify=verify_ssl
    )
    
    response.raise_for_status()
    
    data = response.json() if response.content else {}
    
    if data.get("token"):
        session.headers.update({"Authorization": f"Bearer {data['token']}"})
    
    return session

def get_host_list(url, session, verify_ssl, type):
    response = api.make_request(f"{url}/api/nginx/{type}-hosts", "GET", session=session, verify=verify_ssl)
    
    response.raise_for_status()
    
    return response.json()

def get_stream_list(url, session, verify_ssl):
    response = api.make_request(f"{url}/api/nginx/streams", "GET", session=session, verify=verify_ssl)
    
    response.raise_for_status()
    
    return response.json()

def get_certificate_list(url, session, verify_ssl):
    response = api.make_request(f"{url}/api/nginx/certificates", "GET", session=session, verify=verify_ssl)
    
    response.raise_for_status()
    
    return response.json()

def get_access_lists_list(url, session, verify_ssl):
    response = api.make_request(f"{url}/api/nginx/access-lists", "GET", session=session, verify=verify_ssl)
    
    response.raise_for_status()
    
    return response.json()

def get_npm_inventory(**kwargs):
    url = kwargs.get("url")
    identity = kwargs.get("identity")
    secret = kwargs.get("secret")
    verify_ssl = kwargs.get("verify_ssl")
    
    session = authenticate(url, identity, secret, verify_ssl)
    
    proxy_hosts = get_host_list(url, session, verify_ssl, "proxy")
    redirection_hosts = get_host_list(url, session, verify_ssl, "redirection")    
    dead_hosts = get_host_list(url, session, verify_ssl, "dead")   
    
    streams = get_stream_list(url, session, verify_ssl)
    
    access_lists = get_access_lists_list(url, session, verify_ssl)
    
    certificates = get_certificate_list(url, session, verify_ssl)
    return {
            "proxy_hosts": proxy_hosts,
            "redirection_hosts": redirection_hosts,
            "dead_hosts": dead_hosts,
            "streams": streams,
            "certificates": certificates,
            "access_lists": access_lists
        }