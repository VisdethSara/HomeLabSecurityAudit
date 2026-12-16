from ipaddress import ip_address

import output


def sanitize_inventory(inventory):
    known_ips = []
    stack = [inventory]

    while stack:
        current = stack.pop()

        items = current.items() if isinstance(current, dict) else enumerate(current)

        for key, value in items:
            if isinstance(value, (dict, list)):
                stack.append(value)
                continue

            if not isinstance(value, str):
                continue

            try:
                ip = str(ip_address(value))
            except ValueError:
                continue

            if ip not in known_ips:
                known_ips.append(ip)

            current[key] = f"SAN_IP{known_ips.index(ip)}"

    output.save_file(inventory, "sanitized_inventory.json")
    return inventory
