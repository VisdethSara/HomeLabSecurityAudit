import api, requests, time
import config.config as config

REQUEST_TIMEOUT = 10
EXECUTION_TIMEOUT = 30
POLLING_INTERVAL = 0.5

DEFAULT_OS_INFO = {
    "machine": None,
    "name": "Unknown",
    "id": "unknown",
    "pretty-name": "Unknown",
    "kernel-release": None,
    "version-id": None,
    "kernel-version": None,
    "version": None
}

OS_PACKAGE_MANAGERS = {
    # Debian family
    "debian": "dpkg",
    "ubuntu": "dpkg",
    "linuxmint": "dpkg",
    "kali": "dpkg",
    "pop": "dpkg",
    "raspbian": "dpkg",

    # RHEL family
    "rhel": "rpm",
    "fedora": "rpm",
    "centos": "rpm",
    "rocky": "rpm",
    "almalinux": "rpm",
    "ol": "rpm",

    # SUSE family
    "opensuse-leap": "rpm",
    "opensuse-tumbleweed": "rpm",
    "sles": "rpm",

    # Arch family
    "arch": "pacman",
    "manjaro": "pacman",
    "endeavouros": "pacman",

    # Other Linux distributions
    "alpine": "apk",
    "gentoo": "portage",
    "nixos": "nix",
    "void": "xbps",
    "slackware": "pkgtools",

    # Other operating systems
    "mswindows": "windows",
    "freebsd": "pkg",
    "haos": None,
    
    "unknown": None
}

PACKAGE_MANAGER_COMMANDS = {
    "dpkg": [
        "dpkg-query", "-W",
        r"-f=${Package} ${Version}\n"
    ],
    "rpm": [
        "rpm", "-qa", "--queryformat",
        r"%{NAME} %{EPOCHNUM}:%{VERSION}-%{RELEASE}\n"
    ],
    "pacman": ["pacman", "-Q"],
    "pkg": ["pkg", "query", "%n %v"],
    "unknown": None
}

def get_node_list(url, headers, verify_ssl):
    response = api.make_request(f"{url}/api2/json/nodes", 
                        "GET", 
                        headers=headers,
                        verify=verify_ssl)

    response.raise_for_status()
    
    node_list = []
    
    for node in response.json()["data"]:
        node_list.append({"Node_Name": node["node"], "Node_Status": node["status"]})
        
    return node_list

def get_vm_list(node, url, headers, verify_ssl):
    response = api.make_request(f"{url}/api2/json/nodes/{node}/qemu", 
                        "GET", 
                        headers=headers,
                        verify=verify_ssl)
    
    response.raise_for_status()
        
    vm_list = []

    for vm in response.json()["data"]:
        os = (
            get_vm_os(node, vm["vmid"], url, headers, verify_ssl)
            if vm["status"] == "running"
            else DEFAULT_OS_INFO.copy()
)
        vm_list.append({"id": vm["vmid"], 
                        "name": vm.get("name"), 
                        "status": vm["status"], 
                        "os": os,
                        "packages": get_vm_packages(node, vm["vmid"], url, headers, verify_ssl, os) 
                        if vm["status"] == "running" else []
                    })
            
    return vm_list

def get_vm_os(node, vmid, url, headers, verify_ssl):
    try:
        response = api.make_request(
            f"{url}/api2/json/nodes/{node}/qemu/{vmid}/agent/get-osinfo",
            "GET",
            headers=headers,
            verify=verify_ssl
        )

        response.raise_for_status()
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 500 and "No agent" in e.response.text:
            return DEFAULT_OS_INFO.copy()
        
        else:
            print(f"Error fetching OS info for VM {vmid} on node {node}: {e}")
        return DEFAULT_OS_INFO.copy()

    return response.json()["data"]["result"]

def get_vm_packages(node, vmid, url, headers, verify_ssl, os):
    package_manager = OS_PACKAGE_MANAGERS.get((os.get("id") or "unknown").lower(), None)
    package_manager_command = PACKAGE_MANAGER_COMMANDS.get(package_manager, None)
    
    if package_manager_command is None:
        print(f"Warning: Unsupported OS '{os.get('id')}' for VM {vmid} on node {node}. Cannot retrieve packages.")
        return []
    
    response = api.make_request(f"{url}/api2/json/nodes/{node}/qemu/{vmid}/agent/exec", 
                        "POST", 
                        headers=headers,
                        verify=verify_ssl,
                        json={
                        "command": package_manager_command
                    })
    
    response.raise_for_status()
    
    pid = response.json()["data"]["pid"]
    
    deadline = time.monotonic() + EXECUTION_TIMEOUT
    
    while time.monotonic() < deadline:
        status_response = api.make_request(f"{url}/api2/json/nodes/{node}/qemu/{vmid}/agent/exec-status",
                        "GET",
                        headers=headers,
                        verify=verify_ssl,
                        params={"pid": pid},
                        timeout=REQUEST_TIMEOUT)
        
        status_response.raise_for_status()
        
        if status_response.json()["data"]["exited"]:
            break
        
        time.sleep(POLLING_INTERVAL)
    else:
        raise TimeoutError(f"Package enumeration timed out after {EXECUTION_TIMEOUT} seconds.")
    
    if status_response.json()["data"].get("exitcode") != 0:
        print(f"Warning: Package enumeration command failed for VM {vmid} on node {node}. Exit code: {status_response.json()['data'].get('exitcode')}")
        return []
    
    if status_response.json()["data"].get("out-truncated", False):
        print(f"Warning: Package enumeration output truncated for VM {vmid} on node {node}.")
        return []
    
    packages = []
    
    for line in (status_response.json()["data"].get("out-data") or "").splitlines():
        package_info = line.split()
        if len(package_info) == 2:
            packages.append({"Package_Name": package_info[0], "Package_Version": package_info[1]})
            
    return packages

def get_vm_status(node, vmid, url, headers, verify_ssl):
    response = api.make_request(f"{url}/api2/json/nodes/{node}/qemu/{vmid}/status/current", 
                        "GET", 
                        headers=headers,
                        verify=verify_ssl)
    
    response.raise_for_status()
    
    return response.json()["data"]["status"]

def get_lxc_list(node, url, headers, verify_ssl):
    response = api.make_request(f"{url}/api2/json/nodes/{node}/lxc", 
                        "GET", 
                        headers=headers,
                        verify=verify_ssl)
    
    response.raise_for_status()
    
    lxc_list = []
    
    for lxc in response.json()["data"]:
        os, hostname, unprivileged = (
            get_lxc_config(node, lxc["vmid"], url, headers, verify_ssl)
            if lxc["status"] == "running"
            else DEFAULT_OS_INFO.copy()
        )
        
        priveleged = not unprivileged if unprivileged is not None else None
        
        lxc_list.append({"id": lxc["vmid"], "name": lxc.get("name"), "os": os, "hostname": hostname, "is_privileged": priveleged, "privileged": priveleged, "status": lxc["status"]})

    return lxc_list

def get_lxc_config(node, vmid, url, headers, verify_ssl):
    response = api.make_request(
        f"{url}/api2/json/nodes/{node}/lxc/{vmid}/config",
        "GET",
        headers=headers,
        verify=verify_ssl
    )

    response.raise_for_status()
    
    ostype = response.json()["data"].get("ostype", "unknown")
    hostname = response.json()["data"].get("hostname", "unknown")
    unprivileged = response.json()["data"].get("unprivileged", "unknown")
    
    return ostype, hostname, unprivileged

def get_lxc_status(node, vmid, url, headers, verify_ssl):
    response = api.make_request(f"{url}/api2/json/nodes/{node}/lxc/{vmid}/status/current", 
                        "GET", 
                        headers=headers,
                        verify=verify_ssl)
    
    response.raise_for_status()
    
    return response.json()["data"]["status"]

def get_proxmox_inventory(url, user, api_key, token_name, verify_ssl):
    headers = {"Authorization": f"PVEAPIToken={user}!{token_name}={api_key}"}
    nodes = get_node_list(url, headers, verify_ssl)
    
    vms = {
        node["Node_Name"]: get_vm_list(node["Node_Name"], url, headers, verify_ssl) 
        for node in nodes
        if node["Node_Status"] == "online"
    }
    
    lxcs = {
        node["Node_Name"]: get_lxc_list(node["Node_Name"], url, headers, verify_ssl) 
        for node in nodes
        if node["Node_Status"] == "online"
    }

    return {
        "nodes": nodes,
        "vms": vms,
        "lxcs": lxcs
    }