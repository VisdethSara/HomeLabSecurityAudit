import api
import config.config as config

def get_container_and_vm_list(url, api_key, verify_ssl):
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
            "Container_ID": container["id"],
            "Container_Name": container.get("names"),
            "Container_Status": container["status"]
        })
        
    vm_list = []
    
    for domain in response.json()["data"]["vms"][ "domains" ] or []:
        vm_list.append({
            "VM_ID": domain["id"],
            "VM_Name": domain.get("name"),
            "VM_Status": domain.get("state")
        })
            
    return container_list, vm_list

def get_unraid_inventory(url, api_key, verify_ssl):
    headers = {"x-api-key": api_key}
    
    containers, vms = get_container_and_vm_list(url, api_key, verify_ssl)
    
    return {
        "containers": containers,
        "vms": vms
    }