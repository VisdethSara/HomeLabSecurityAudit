import api, json, numpy as np
import config.config as config

url = config.prefs["Proxmox"]["url"]
user = config.prefs["Proxmox"]["user"]
api_key = config.prefs["Proxmox"]["api_key"]
token_name = config.prefs["Proxmox"]["token_name"]
verify_ssl = config.prefs["Proxmox"]["verify_ssl"]

HEADERS={"Authorization": f"PVEAPIToken={user}!{token_name}={api_key}"}

def get_node_list():
    response = api.make_request(f"{url}/api2/json/nodes", 
                        "GET", 
                        headers=HEADERS,
                        verify=verify_ssl)

    response.raise_for_status()
    
    node_list = []
    
    for node in response.json()["data"]:
        node_list.append({"Node_Name": node["node"], "Node_Status": node["status"]})
        
    return node_list

def get_vm_list(node):
    response = api.make_request(f"{url}/api2/json/nodes/{node}/qemu", 
                        "GET", 
                        headers=HEADERS,
                        verify=verify_ssl)
    
    response.raise_for_status()
        
    vm_list = []

    for vm in response.json()["data"]:
        vm_list.append({"VMID": vm["vmid"], "VM_Name": vm.get("name"), "VM_Status": vm["status"]})
            
    return vm_list

def get_vm_status(node, vmid):
    response = api.make_request(f"{url}/api2/json/nodes/{node}/qemu/{vmid}/status/current", 
                        "GET", 
                        headers=HEADERS,
                        verify=verify_ssl)
    
    response.raise_for_status()
    
    return response.json()["data"]["status"]

def get_lxc_list(node):
    response = api.make_request(f"{url}/api2/json/nodes/{node}/lxc", 
                        "GET", 
                        headers=HEADERS,
                        verify=verify_ssl)
    
    response.raise_for_status()
    
    lxc_list = []
    
    for lxc in response.json()["data"]:
        lxc_list.append({"VMID": lxc["vmid"], "VM_Name": lxc.get("name"), "VM_Status": lxc["status"]})

    return lxc_list

def get_lxc_status(node, vmid):
    response = api.make_request(f"{url}/api2/json/nodes/{node}/lxc/{vmid}/status/current", 
                        "GET", 
                        headers=HEADERS,
                        verify=verify_ssl)
    
    response.raise_for_status()
    
    return response.json()["data"]["status"]

def get_proxmox_inventory():
    nodes = get_node_list()
    
    vms = {
        node["Node_Name"]: get_vm_list(node["Node_Name"]) 
        for node in nodes
        if node["Node_Status"] == "online"
    }
    
    lxcs = {
        node["Node_Name"]: get_lxc_list(node["Node_Name"]) 
        for node in nodes
        if node["Node_Status"] == "online"
    }

    return {
        "nodes": nodes,
        "vms": vms,
        "lxcs": lxcs
    }

print(json.dumps(get_proxmox_inventory(), indent=4))