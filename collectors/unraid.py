import api
import config.config as config

def get_container_and_vm_list(url, api_key, verify_ssl, skip_packages=False):
    headers = {"x-api-key": api_key}
    response = api.make_request(f"{url}/graphql", "POST", 
        headers=headers, 
        verify=verify_ssl, 
        json={
            "query": """
                query{ 
                    docker {
                        containers {
                            id
                            names
                            status
                            autoStart
                            networkSettings
                        }
                    } 
                    vms {
                        id
                        domains {
                        id
                        name
                        state
                        }
                    }
                }
            """
        }
    )
    response.raise_for_status()
    
    container_list = []
    
    for container in response.json()["data"]["docker"]["containers"] or []:
        container_list.append({
            "id": container["id"],
            "name": container.get("names"),
            "status": container["status"]
        })
        
    vm_list = []
    
    for domain in response.json()["data"]["vms"][ "domains" ] or []:
        vm_list.append({
            "id": domain["id"],
            "name": domain.get("name"),
            "status": domain.get("state")
        })
            
    return container_list, vm_list

def get_unraid_inventory(**kwargs):
    url = kwargs.get("url")
    api_key = kwargs.get("api_key")
    verify_ssl = kwargs.get("verify_ssl")
    skip_packages = kwargs.get("skip_packages", False)
    
    headers = {"x-api-key": api_key}
    
    containers, vms = get_container_and_vm_list(url, api_key, verify_ssl)
    
    return {
        "containers": containers,
        "vms": vms
    }