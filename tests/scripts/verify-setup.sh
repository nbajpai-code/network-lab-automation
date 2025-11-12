#!/bin/bash

# Script to verify the Network Lab Automation setup
# Usage: ./verify-setup.sh

echo "=========================================="
echo "Network Lab Automation - Setup Verification"
echo "=========================================="
echo ""

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to check service health
check_service() {
    local service_name=$1
    local url=$2
    local expected_status=$3

    echo -n "Checking ${service_name}... "

    if command -v curl &> /dev/null; then
        response=$(curl -s -o /dev/null -w "%{http_code}" "${url}" 2>/dev/null)
        if [ "$response" -eq "$expected_status" ] || [ "$response" -eq 200 ]; then
            echo -e "${GREEN}✓ OK${NC} (HTTP ${response})"
            return 0
        else
            echo -e "${RED}✗ FAILED${NC} (HTTP ${response})"
            return 1
        fi
    else
        echo -e "${YELLOW}⚠ SKIPPED${NC} (curl not available)"
        return 2
    fi
}

# Function to check Docker container
check_container() {
    local container_name=$1

    if command -v docker &> /dev/null; then
        if docker ps --format '{{.Names}}' | grep -q "^${container_name}$"; then
            echo -e "${GREEN}✓${NC} Container '${container_name}' is running"
            return 0
        else
            echo -e "${RED}✗${NC} Container '${container_name}' is NOT running"
            return 1
        fi
    else
        echo -e "${YELLOW}⚠${NC} Docker command not available"
        return 2
    fi
}

echo "1. Checking Docker Containers:"
echo "------------------------------"
check_container "netlab-elasticsearch"
check_container "netlab-logstash"
check_container "netlab-kibana"
check_container "netlab-n8n"
check_container "netlab-grafana"
echo ""

echo "2. Checking Service Endpoints:"
echo "------------------------------"
check_service "Elasticsearch" "http://localhost:9200" 200
check_service "Kibana" "http://localhost:5601/api/status" 200
check_service "n8n" "http://localhost:5678/healthz" 200
check_service "Grafana" "http://localhost:3000/api/health" 200
echo ""

echo "3. Checking Logstash Ports:"
echo "---------------------------"
if command -v nc &> /dev/null; then
    echo -n "UDP Port 514 (syslog)... "
    if nc -zvu localhost 514 2>&1 | grep -q "succeeded"; then
        echo -e "${GREEN}✓ OPEN${NC}"
    else
        echo -e "${YELLOW}⚠ CLOSED or FILTERED${NC}"
    fi

    echo -n "TCP Port 5000 (test)... "
    if nc -zv localhost 5000 2>&1 | grep -q "succeeded"; then
        echo -e "${GREEN}✓ OPEN${NC}"
    else
        echo -e "${YELLOW}⚠ CLOSED${NC}"
    fi
else
    echo -e "${YELLOW}⚠ netcat not available, skipping port checks${NC}"
fi
echo ""

echo "4. Checking Elasticsearch Indices:"
echo "-----------------------------------"
if command -v curl &> /dev/null; then
    indices=$(curl -s "http://localhost:9200/_cat/indices/network-syslogs-*?v" 2>/dev/null)
    if [ -n "$indices" ]; then
        echo "$indices"
    else
        echo -e "${YELLOW}⚠ No network-syslogs indices found yet${NC}"
        echo "  (This is normal if you haven't sent any logs yet)"
    fi
else
    echo -e "${YELLOW}⚠ curl not available${NC}"
fi
echo ""

echo "5. System Resources:"
echo "--------------------"
if command -v docker &> /dev/null; then
    echo "Docker containers resource usage:"
    docker stats --no-stream --format "table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}" \
        netlab-elasticsearch netlab-logstash netlab-kibana netlab-n8n netlab-grafana 2>/dev/null || \
        echo -e "${YELLOW}⚠ Unable to get container stats${NC}"
else
    echo -e "${YELLOW}⚠ Docker not available${NC}"
fi
echo ""

echo "=========================================="
echo "Access Points:"
echo "=========================================="
echo "  Kibana Dashboard:    http://localhost:5601"
echo "  Grafana Dashboard:   http://localhost:3000 (admin/netlab2024)"
echo "  n8n Workflows:       http://localhost:5678 (admin/netlab2024)"
echo "  Elasticsearch API:   http://localhost:9200"
echo ""
echo "Next Steps:"
echo "  1. Run './send-test-logs.sh' to send sample syslog messages"
echo "  2. Access Kibana to create visualizations and dashboards"
echo "  3. Import n8n workflows from ../n8n/workflows/"
echo "  4. Configure your network devices to send syslogs to this server"
echo ""
echo "=========================================="
