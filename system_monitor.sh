#!/bin/bash

# defining the threshold values
CPU_THRESHOLD=80
MEMORY_THRESHOLD=80
DISK_THRESHOLD=80

# Log file location
LOG_FILE="$HOME/system_monitor.log"

# ALERT
send_alert() {
    echo "$(tput setaf 1)ALERT: $1 USAGE EXCEEDED THRESHOLD! CURRENT VALUE: $2%$(tput sgr0)"
}

# Logging function
log_stats() {
    local timestamp
    timestamp=$(date "+%Y-%m-%d %H:%M:%S")
    echo "$timestamp | CPU: $cpu_usage% | Memory: $memory_usage% | Disk: $disk_usage%" >> "$LOG_FILE"
}

while true; do
    # Monitor CPU usage
    cpu_usage=$(top -bn1 | grep "Cpu(s)" | awk '{print $2 + $4}')
    cpu_usage=${cpu_usage%.*}

    # Monitor memory usage
    memory_usage=$(free | awk '/Mem/ {printf("%3.1f", ($3/$2) * 100)}')
    memory_usage=${memory_usage%.*}

    # Monitor disk usage
    disk_usage=$(df -h / | awk '/\// {print $(NF-1)}')
    disk_usage=${disk_usage%?} # Remove % sign

    # Clear screen and show current stats
    clear
    echo "Resource Usage:"
    echo "CPU: $cpu_usage%"
    echo "Memory: $memory_usage%"
    echo "Disk: $disk_usage%"
    echo "Logging to: $LOG_FILE"

    # Alerts
    if (( cpu_usage >= CPU_THRESHOLD )); then
        send_alert "CPU" "$cpu_usage"
    fi

    if (( memory_usage >= MEMORY_THRESHOLD )); then
        send_alert "Memory" "$memory_usage"
    fi

    if (( disk_usage >= DISK_THRESHOLD )); then
        send_alert "Disk" "$disk_usage"
    fi

    # Log after every cycle
    log_stats

    sleep 2
done
