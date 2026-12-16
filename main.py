import argparse
import json
import time

import output
import sanitize
from collectors import npm, proxmox, unraid
from config import config

COLLECTORS = {
    "proxmox": proxmox.get_proxmox_inventory,
    "unraid": unraid.get_unraid_inventory,
    "npm": npm.get_npm_inventory,
}

parser = argparse.ArgumentParser(description="Collect inventory from various services.")
parser.add_argument(
    "--service",
    "-s",
    type=str,
    choices=COLLECTORS.keys(),
    nargs="+",
    help="Collect inventory from specified services. If not provided, all enabled services will be collected.",
)
parser.add_argument(
    "--instance",
    "-i",
    type=str,
    nargs="+",
    help="Collect inventory from specified instances. If not provided, all enabled instances will be collected.",
)
parser.add_argument(
    "--output",
    "-o",
    type=str,
    nargs="+",
    help="Output the inventory to specified file. If not provided, the output will be printed to the console.",
)
parser.add_argument(
    "--format",
    "-f",
    type=str,
    choices=["json", "yaml", "csv", "html"],
    nargs="?",
    help="Format the output. If not provided, the JSON will be used.",
)
parser.add_argument(
    "--sanitize", action="store_true", help="Sanitize sensitive information in the output. (WIP)"
)
parser.add_argument(
    "--skip-packages",
    action="store_true",
    help="Skip package collection. This can speed up the inventory process.",
)

args = parser.parse_args()

if args.output:
    parser.error("Output selection is not yet implemented.")  # TODO: Implement output selection
if args.instance:
    parser.error("Instance selection is not yet implemented.")  # TODO: Implement instance selection
if args.format:
    parser.error("Format selection is not yet implemented.")  # TODO: Implement format selection
if args.sanitize:
    parser.error("Sanitization is not yet implemented.")  # TODO: Implement sanitization

inventory = {}
services_enumerated = 0
time_started = time.time()

selected_services = args.service or COLLECTORS.keys()

for service_type in selected_services:
    collector = COLLECTORS[service_type]

    for name, service in config.get_services(service_type).items():
        if service["enabled"]:
            inventory[name] = collector(**service, skip_packages=True)
            services_enumerated += 1

if args.sanitize:
    inventory = sanitize.sanitize_inventory(inventory)
if args.output:
    output.save_file(inventory, args.output[0])
else:
    print(json.dumps(inventory, indent=4))
print(
    f"Inventory collection completed for {services_enumerated} services in {time.time() - time_started:.2f} seconds."
)
