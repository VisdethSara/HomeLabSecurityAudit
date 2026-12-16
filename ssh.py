import asyncssh


def authenticate(host, username, **kwargs):
    password = kwargs.get("password")
    private_key = kwargs.get("private_key")
    certificate = kwargs.get("certificate")
    passphrase = kwargs.get("passphrase")
    port = kwargs.get("port", 22)
    timeout = kwargs.get("timeout", 10)

    return asyncssh.connect(
        host,
        username=username,
        password=password,
        client_keys=private_key,
        port=port,
        client_certs=certificate,
        passphrase=passphrase,
        connect_timeout=timeout
    )

async def execute_command(connection, command):
    result = await connection.run(command, check=True)
    return result.stdout
