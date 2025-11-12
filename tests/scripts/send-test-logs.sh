#!/bin/bash

# Script to send test syslog messages to the Logstash pipeline
# Usage: ./send-test-logs.sh [logstash_host] [logstash_port]

LOGSTASH_HOST="${1:-localhost}"
LOGSTASH_PORT="${2:-5000}"
LOG_FILE="../sample-logs/cisco-router-samples.log"

echo "=========================================="
echo "Network Lab Automation - Test Log Sender"
echo "=========================================="
echo "Target: ${LOGSTASH_HOST}:${LOGSTASH_PORT}"
echo "Log file: ${LOG_FILE}"
echo ""

# Check if netcat is available
if ! command -v nc &> /dev/null; then
    echo "Error: netcat (nc) is not installed. Please install it first."
    echo "  macOS: brew install netcat"
    echo "  Ubuntu/Debian: sudo apt-get install netcat"
    exit 1
fi

# Check if log file exists
if [ ! -f "${LOG_FILE}" ]; then
    echo "Error: Log file not found at ${LOG_FILE}"
    exit 1
fi

echo "Sending test logs..."
echo ""

# Counter for logs sent
TOTAL_LOGS=0
HIGH_COUNT=0
MEDIUM_COUNT=0
LOW_COUNT=0

# Read the log file and send each line
while IFS= read -r line; do
    # Skip empty lines and comments
    if [[ -z "$line" ]] || [[ "$line" == \#* ]]; then
        if [[ "$line" == \#* ]]; then
            echo ""
            echo "${line}"
        fi
        continue
    fi

    # Count severity levels
    if echo "$line" | grep -qE "(%.*-[0-2]-|down|fail|critical|emergency|alert|PSECURE_VIOLATION|OVERTEMP|STACK_LINK_CHANGE)"; then
        ((HIGH_COUNT++))
        echo "[HIGH] $line"
    elif echo "$line" | grep -qE "(%.*-[3-4]-|warning|ADJCHG|CONFIG_I|STATECHANGE)"; then
        ((MEDIUM_COUNT++))
        echo "[MEDIUM] $line"
    else
        ((LOW_COUNT++))
        echo "[LOW] $line"
    fi

    # Send the log via UDP to Logstash
    echo "$line" | nc -u -w1 "${LOGSTASH_HOST}" "${LOGSTASH_PORT}"

    ((TOTAL_LOGS++))

    # Small delay to avoid overwhelming the system
    sleep 0.1

done < "${LOG_FILE}"

echo ""
echo "=========================================="
echo "Summary:"
echo "  Total logs sent: ${TOTAL_LOGS}"
echo "  HIGH severity: ${HIGH_COUNT}"
echo "  MEDIUM severity: ${MEDIUM_COUNT}"
echo "  LOW severity: ${LOW_COUNT}"
echo "=========================================="
echo ""
echo "Check the following to verify logs are being processed:"
echo "  1. Kibana: http://localhost:5601"
echo "  2. Elasticsearch: curl http://localhost:9200/network-syslogs-*/_count"
echo "  3. n8n workflows: http://localhost:5678"
echo ""
