from collectors import proxmox, unraid, npm
import json, argparse
import config.config as config

COLLECTORS = {
    "proxmox": proxmox.get_proxmox_inventory,
    "unraid": unraid.get_unraid_inventory,
    "npm": npm.get_npm_inventory
}

parser = argparse.ArgumentParser(
    description="Collect inventory from various services."
)
parser.add_argument(
    "--service", "-s",
    type=str, 
    choices=COLLECTORS.keys(),
    nargs="+",
    help="Collect inventory from specified services. If not provided, all enabled services will be collected."
)
args = parser.parse_args()

inventory = {}

selected_services = args.service or COLLECTORS.keys()

for service_type in selected_services:
    collector = COLLECTORS[service_type]
    
    for name, service in config.get_services(service_type).items():
        if service["enabled"]:
            inventory[name] = collector(**service)
    
print(json.dumps(inventory, indent=4))