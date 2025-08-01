#!/bin/bash
machine=$1
service=$2

log() {
    echo "{\"level\":\"$1\",\"message\":\"$2\",\"ip\":\"$3\",\"timestamp\":\"$(date '+%Y-%m-%dT%H:%M:%S.%6N')\"}" >> logs/provisioning.log
    echo "$2"
}

log INFO "Installing $service on $machine..." "$machine"
sleep 5
log INFO "$service installed on $machine" "$machine"
