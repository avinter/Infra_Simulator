from .logger import log_machine_created

def create_machine(ip, name, os, cpu, ram):
    machine = {
        "ip": ip,
        "name": name,
        "os": os,
        "cpu": cpu,
        "ram": ram
    }
    log_machine_created(ip, name)
    return machine

def machine_to_dict(machine):
    return machine