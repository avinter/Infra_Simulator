import json
import subprocess
import re
from jsonschema import validate, ValidationError
from src.machine import create_machine, machine_to_dict
from src.logger import log_info, log_error, log_provisioning_start, log_provisioning_end

machine_schema = {
    "type": "object",
    "properties": {
        "ip": {"type": "string", "minLength": 1},
        "name": {"type": "string", "minLength": 1},
        "os": {"type": "string", "minLength": 1},
        "cpu": {"type": "number", "minimum": 0.1},
        "ram": {"type": "number", "minimum": 0.1}
    },
    "required": ["ip", "name", "os", "cpu", "ram"]
}

def validate_machine_data(machine_data):
    try:
        validate(instance=machine_data, schema=machine_schema)
        return True
    except ValidationError:
        return False

# Gets input from user, yes\no
def get_user_input():
    while True:
        yes_no = input("do you want to create a machine? yes/no: ")
        if not validate_yes_no(yes_no):
            log_error("Please enter yes/y or no/n", "input_validation")
            continue
        yes_no = yes_no.lower().strip()
        break
    
    mylist = []
    while yes_no in ["yes", "y"]:
        machine_name = input("Enter machine name: ")
        
        while True:
            machine_ip = input("Enter machine IP: ")
            if not validate_ip(machine_ip):
                log_error("Invalid IP address", machine_ip)
                continue
            break
            
        while True:
            os = input("Enter OS (Windows/Linux/Mac): ")
            if not validate_os(os):
                log_error("OS must be Windows, Linux, or Mac", "input_validation")
                continue
            break
            
        while True:
            cpu = input("Enter CPU: ")
            if not validate_cpu(cpu):
                log_error("CPU must be a positive number", "input_validation")
                continue
            break
            
        while True:
            ram = input("Enter RAM: ")
            if not validate_ram(ram):
                log_error("RAM must be a positive number", "input_validation")
                continue
            break
        
        cpu_value = float(cpu) if '.' in cpu else int(cpu)
        ram_value = float(ram) if '.' in ram else int(ram)
        mylist.append({"ip": machine_ip, "name": machine_name, "os": os, "cpu": cpu_value, "ram": ram_value})
        
        while True:
            yes_no = input("do you want to create another machine? yes/no: ")
            if not validate_yes_no(yes_no):
                log_error(":invalid input - Please enter yes/y or no/n", "")
                continue
            yes_no = yes_no.lower().strip()
            break

    # Log all the created machines
    log_info("all machines: " + str(mylist), "")
    return mylist

def validate_ip(ip):
    ip_pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
    if not re.match(ip_pattern, ip):
        return False
    parts = ip.split('.')
    for part in parts:
        if int(part) > 255:
            return False
    return True

def validate_yes_no(response):
    return response.lower().strip() in ["yes", "y", "no", "n"]

def validate_os(os):
    valid_os = ["windows", "linux", "mac"]
    return os.lower().strip() in valid_os

def validate_ram(ram):
    try:
        ram_float = float(ram)
        return ram_float > 0
    except ValueError:
        return False
    
def validate_cpu(cpu):
    try:
        cpu_float = float(cpu)
        return cpu_float > 0
    except ValueError:
        return False

def validate(machine_ip, ram):
    if not machine_ip or not ram:
        raise ValueError("Invalid input")
    if not validate_ip(machine_ip):
        raise ValueError("Invalid IP address")

# run bash script install.sh
def run_setup_script(machine_name, service):
    try:
        subprocess.run(["bash", "scripts/install.sh", machine_name, service], check=True)
        log_info(f"{service} installation completed on {machine_name}", machine_name)
    except subprocess.CalledProcessError as e:
        log_info(f"Failed to install {service}: {e}", "")

# Opens instances.json, reads the content
def main():
    try:
        with open("configs/instances.json", "r") as f:
            existing_instances = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        existing_instances = []
    
    new_instances = get_user_input()
    # append to instances.json
    existing_instances.extend(new_instances)
    
    with open("configs/instances.json", "w") as f:
        json.dump(existing_instances, f, indent=4)
    log_info("Saved to JSON", "")
    
    for machine_data in new_instances:
        try:
            machine_ip = machine_data["ip"]
            machine_name = machine_data["name"]
            log_provisioning_start(machine_ip, machine_name)
            machine = create_machine(machine_ip, machine_name, machine_data["os"], 
                                    machine_data["cpu"], machine_data["ram"])
            log_info(f"Machine created: {machine_to_dict(machine)}", machine_ip)
            
            run_setup_script(machine_ip, "nginx")
            
            log_provisioning_end(machine_ip, machine_name)
        except Exception as e:
            log_info(f"Error processing machine {machine_ip}: {e}", machine_ip)
            continue

if __name__ == "__main__":
    main()