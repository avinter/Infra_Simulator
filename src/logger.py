import logging
import json
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler()]
)

def log_json(level, message, ip):
    try:
        log_entry = {
            "level": level,
            "message": message,
            "ip": ip,
            "timestamp": datetime.now().strftime("%Y-%m-%dT%H:%M:%S.%f")
        }
        with open('logs/provisioning.log', 'a') as f:
            f.write(json.dumps(log_entry) + '\n')
    except Exception as e:
        print(f"Logging error: {e}")

def log_info(message, ip):
    logging.info(message)
    log_json("INFO", message, ip)

def log_error(message, ip):
    logging.error(message)
    log_json("ERROR", message, ip)

def log_machine_created(ip, name=None):
    if name:
        log_info(f"Machine {name} ({ip}) created", ip)
    else:
        log_info(f"Machine {ip} created", ip)

def log_provisioning_start(ip, name=None):
    if name:
        log_info(f"Provisioning started for {name} ({ip})", ip)
    else:
        log_info(f"Provisioning started for {ip}", ip)

def log_provisioning_end(ip, name=None):
    if name:
        log_info(f"Provisioning completed for {name} ({ip})", ip)
    else:
        log_info(f"Provisioning completed for {ip}", ip)