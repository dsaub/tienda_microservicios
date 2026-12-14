import json
import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
TERRAFORM_DIR = BASE_DIR.parent.parent / "terraform"


def get_terraform_outputs():
    result = subprocess.run(
        ["terraform", "output", "-json"],
        cwd=TERRAFORM_DIR,
        capture_output=True,
        text=True,
        check=True,
    )

    return json.loads(result.stdout)


def create_host(vm, connection):
    project = connection["project_id"]
    zone = vm["zone"]

    proxy = (
        "gcloud compute start-iap-tunnel %h %p "
        "--listen-on-stdin "
        f"--project={project} "
        f"--zone={zone} "
        "--verbosity=warning"
    )

    return {
        "ansible_host": vm["instance_name"],
        "private_ip": vm["private_ip"],
        "ansible_ssh_common_args": f'-o ProxyCommand="{proxy}"',
    }


def main():
    outputs = get_terraform_outputs()

    connection = outputs["ansible_connection"]["value"]
    gateway = outputs["ansible_gateway"]["value"]
    microservices = outputs["microservices"]["value"]

    inventory = {
        "all": {
            "vars": {
                "ansible_user": connection["ssh_user"],
                "ansible_ssh_private_key_file": connection["ssh_key"],
                "ansible_python_interpreter": "/usr/bin/python3",
            },
            "children": {
                "gateways": {
                    "hosts": {
                        "gateway": create_host(gateway, connection)
                    }
                },
                "microservices": {
                    "hosts": {
                        name: create_host(vm, connection)
                        for name, vm in microservices.items()
                    }
                },
            },
        }
    }

    destination = BASE_DIR / "hosts.json"

    destination.write_text(
        json.dumps(inventory, indent=2) + "\n"
    )

    print(f"Inventario generado: {destination}")


if __name__ == "__main__":
    main()