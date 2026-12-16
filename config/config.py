import hashlib
import json
import os
from copy import deepcopy
from getpass import getpass
from pathlib import Path

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

CONFIG_DIR = Path(__file__).resolve().parent
PREF_JSON = CONFIG_DIR / "prefs.json"

DEFAULT_PREFS = {
    "Services": {
        "example_service": {
            "enabled": False,
            "type": "example",
            "connection_info": "Service-specific fields (see the example for your service)",
        },
        "Proxmox_1": {
            "enabled": False,
            "type": "proxmox",
            "url": "https://proxmox.example.com",
            "user": "root@pam",
            "token_name": "your_token_name",
            "api_key": "your_api_key",
            "verify_ssl": True,
        },
        "Unraid_1": {
            "enabled": False,
            "type": "unraid",
            "url": "https://unraid.example.com",
            "api_key": "your_api_key",
            "verify_ssl": True,
        },
        "NPM_1": {
            "enabled": False,
            "type": "npm",
            "url": "https://npm.example.com",
            "identity": "me@example.com",
            "secret": "your_secret",
            "verify_ssl": True,
        },
    }
}

ENCRYPTED_FIELDS = ["api_key", "secret", "url"]
ENC_PREFIX = "ENC:v1"


def load_config(passphrase=None):
    passphrase = get_passphrase(passphrase)

    if not PREF_JSON.exists():
        save_config(DEFAULT_PREFS, passphrase=passphrase)

    try:
        with PREF_JSON.open("r", encoding="utf-8") as file:
            prefs = json.load(file)
    except json.JSONDecodeError:
        print("Error: Invalid JSON in config file.")
        return DEFAULT_PREFS

    decrypted_prefs = decrypt_sensitive_fields(prefs, passphrase)

    if not check_encryption_status(prefs):
        print("Warning: Some sensitive fields are not encrypted. Encrypting now...")
        save_config(prefs, passphrase=passphrase)

    return decrypted_prefs


def get_passphrase(passphrase=None):
    if passphrase is None:
        passphrase = getpass("Enter configuration passphrase: ")

    if not passphrase:
        raise ValueError("Passphrase cannot be empty.")

    return passphrase


def derive_aes_key(passphrase, salt):
    kdf = Scrypt(
        salt=salt,
        length=32,
        n=2**17,
        r=8,
        p=1,
    )
    return kdf.derive(passphrase.encode())


def check_encryption_status(prefs):
    for name, service in prefs.get("Services", {}).items():
        for field in ENCRYPTED_FIELDS:
            enc_name = hashlib.sha256(f"{name}_{field}".encode()).hexdigest()

            if field in service and not service[field].startswith(f"{ENC_PREFIX}:{enc_name}:"):
                return False
    return True


def encrypt_sensitive_fields(prefs, passphrase=None):
    prefs = deepcopy(prefs)
    passphrase = get_passphrase(passphrase)

    for name, service in prefs.get("Services", {}).items():
        for field in ENCRYPTED_FIELDS:
            enc_name = hashlib.sha256(f"{name}_{field}".encode()).hexdigest()

            if field in service and not service[field].startswith(f"{ENC_PREFIX}:{enc_name}:"):
                salt = os.urandom(16)
                nonce = os.urandom(12)

                key = derive_aes_key(passphrase, salt)
                aesgcm = AESGCM(key)

                ciphertext = aesgcm.encrypt(nonce, service[field].encode(), enc_name.encode())

                service[field] = f"{ENC_PREFIX}:{enc_name}:{salt.hex()}:{nonce.hex()}:{ciphertext.hex()}"

    return prefs


def decrypt_sensitive_fields(prefs, passphrase=None):
    prefs = deepcopy(prefs)
    passphrase = get_passphrase(passphrase)

    for name, service in prefs.get("Services", {}).items():
        for field in ENCRYPTED_FIELDS:
            enc_name = hashlib.sha256(f"{name}_{field}".encode()).hexdigest()

            if field not in service:
                continue

            if not service[field].startswith("ENC:"):
                continue

            if not service[field].startswith(f"{ENC_PREFIX}:{enc_name}:"):
                raise ValueError(f"Invalid encrypted field: {name}.{field}")
            try:
                marker, version, identifier, salt_hex, nonce_hex, ciphertext_hex = service[field].split(":")
                salt = bytes.fromhex(salt_hex)
                nonce = bytes.fromhex(nonce_hex)
                ciphertext = bytes.fromhex(ciphertext_hex)

                key = derive_aes_key(passphrase, salt)
                aesgcm = AESGCM(key)

                decrypted_value = aesgcm.decrypt(nonce, ciphertext, enc_name.encode()).decode()

                service[field] = decrypted_value
            except InvalidTag as exc:
                raise ValueError(
                    f"Authentication failed for {name}.{field}: incorrect passphrase or corrupted ciphertext."
                ) from exc
    return prefs


def save_config(new_prefs: dict, save_file=PREF_JSON, passphrase=None):
    passphrase = get_passphrase(passphrase)
    temp_file = Path(f"{PREF_JSON}.tmp")

    decrypt_sensitive_fields(new_prefs, passphrase)
    new_prefs = encrypt_sensitive_fields(new_prefs, passphrase)
    
    try:
        with open(temp_file, "w", encoding="utf-8") as file:
            json.dump(new_prefs, file, indent=4)

        temp_file.replace(PREF_JSON)

    except (OSError, TypeError, ValueError) as e:
        temp_file.unlink(missing_ok=True)
        print(f"Error: Failed to save config: {e}")


def get_services(service_type=None):
    services = {
        name: service
        for name, service in prefs["Services"].items()
        if name != "example_service"
        and service["enabled"]
        and (service_type is None or service["type"] == service_type)
    }

    return services


prefs = load_config()
