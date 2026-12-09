from collectors import proxmox, unraid, npm
import json
import config.config as config

inventory = {}

for name, service in config.get_services("proxmox").items():
    inventory[name] = proxmox.get_proxmox_inventory(
        service["url"],
        service["user"],
        service["api_key"],
        service["token_name"],
        service["verify_ssl"]
    )
    
for name, service in config.get_services("unraid").items():
    inventory[name] = unraid.get_unraid_inventory(
        service["url"],
        service["api_key"],
        service["verify_ssl"]
    )
    
for name, service in config.get_services("npm").items():
    inventory[name] = npm.get_npm_inventory(
        service["url"],
        service["identity"],
        service["secret"],
        service["verify_ssl"]
    )
    
print(json.dumps(inventory, indent=4))