# Testing Guide - Network Lab Automation

## Prerequisites

Before running tests, ensure Docker Desktop is running:

### macOS
1. Open Docker Desktop application
2. Wait for the Docker icon in the menu bar to show "Docker Desktop is running"
3. Verify with: `docker ps` (should not show errors)

### Verify Docker is Running

```bash
# Check Docker daemon
docker info

# Should show Docker version info, not connection errors
```

## Complete Test Procedure

### Step 1: Navigate to Project Directory

```bash
cd /Users/nirajbajpai/n8n/network-lab-automation
```

### Step 2: Start the System

```bash
# Start all services in detached mode
docker-compose up -d

# Expected output:
# Creating network netlab ... done
# Creating netlab-elasticsearch ... done
# Creating netlab-logstash ... done
# Creating netlab-kibana ... done
# Creating netlab-n8n ... done
# Creating netlab-grafana ... done
```

### Step 3: Monitor Startup (2-3 minutes)

```bash
# Watch logs from all services
docker-compose logs -f

# Look for these success messages:
# - Elasticsearch: "Cluster health status changed from [RED] to [GREEN]"
# - Logstash: "Successfully started Logstash API endpoint"
# - Kibana: "http server running at http://0.0.0.0:5601"
# - n8n: "Editor is now accessible via: http://0.0.0.0:5678"
# - Grafana: "HTTP Server Listen"

# Press Ctrl+C to exit logs
```

### Step 4: Check Container Status

```bash
# List running containers
docker-compose ps

# All services should show "healthy" or "running"
# Example output:
#          Name                        State          Ports
# ---------------------------------------------------------------
# netlab-elasticsearch    running (healthy)   9200/tcp, 9300/tcp
# netlab-logstash        running (healthy)   514/tcp, 5000/tcp
# netlab-kibana          running (healthy)   5601/tcp
# netlab-n8n             running (healthy)   5678/tcp
# netlab-grafana         running             3000/tcp
```

### Step 5: Run Verification Script

```bash
cd tests/scripts
./verify-setup.sh

# Expected output with green checkmarks:
# ==========================================
# Network Lab Automation - Setup Verification
# ==========================================
#
# 1. Checking Docker Containers:
# ✓ Container 'netlab-elasticsearch' is running
# ✓ Container 'netlab-logstash' is running
# ✓ Container 'netlab-kibana' is running
# ✓ Container 'netlab-n8n' is running
# ✓ Container 'netlab-grafana' is running
#
# 2. Checking Service Endpoints:
# Checking Elasticsearch... ✓ OK (HTTP 200)
# Checking Kibana... ✓ OK (HTTP 200)
# Checking n8n... ✓ OK (HTTP 200)
# Checking Grafana... ✓ OK (HTTP 200)
```

### Step 6: Send Test Logs

```bash
./send-test-logs.sh

# Expected output:
# ==========================================
# Network Lab Automation - Test Log Sender
# ==========================================
# Target: localhost:5000
# Log file: ../sample-logs/cisco-router-samples.log
#
# Sending test logs...
#
# # HIGH SEVERITY - Interface Down Events
# [HIGH] Jan 15 10:23:45 router1.lab.local %LINK-3-UPDOWN: Interface GigabitEthernet0/1, changed state to down
# [HIGH] Jan 15 10:24:12 router1.lab.local %LINEPROTO-5-UPDOWN: Line protocol on Interface GigabitEthernet0/1, changed state to down
# ...
#
# ==========================================
# Summary:
#   Total logs sent: 60
#   HIGH severity: 18
#   MEDIUM severity: 20
#   LOW severity: 22
# ==========================================
```

### Step 7: Verify Logs in Elasticsearch

```bash
# Wait a few seconds for indexing, then check
curl http://localhost:9200/network-syslogs-*/_count

# Expected output (JSON):
# {
#   "count": 60,
#   "_shards": {
#     "total": 1,
#     "successful": 1,
#     "skipped": 0,
#     "failed": 0
#   }
# }
```

### Step 8: View Recent Logs

```bash
# Get the 5 most recent logs
curl -s http://localhost:9200/network-syslogs-*/_search?size=5&sort=@timestamp:desc | python3 -m json.tool

# Should show 5 log entries with parsed fields
```

### Step 9: Check High Severity Logs

```bash
# Query for HIGH severity logs
curl -s -X GET "http://localhost:9200/network-syslogs-*/_search" \
  -H 'Content-Type: application/json' \
  -d '{"query": {"match": {"severity_category": "HIGH"}}, "size": 5}' | \
  python3 -m json.tool

# Should return HIGH severity events like interface down, BGP failures, etc.
```

### Step 10: Access Web Interfaces

```bash
# Open all dashboards
open http://localhost:5601  # Kibana
open http://localhost:3000  # Grafana (admin/netlab2024)
open http://localhost:5678  # n8n (admin/netlab2024)
```

## Visual Verification in Kibana

### 1. Create Index Pattern

1. Open http://localhost:5601
2. Click hamburger menu (☰) → Management → Stack Management
3. Click "Index Patterns" under Kibana
4. Click "Create index pattern"
5. Enter: `network-syslogs-*`
6. Click "Next step"
7. Select time field: `@timestamp`
8. Click "Create index pattern"

### 2. View Logs in Discover

1. Click hamburger menu (☰) → Analytics → Discover
2. You should see 60 documents
3. Expand a log entry to see parsed fields:
   - `hostname`: router1.lab.local
   - `severity_category`: HIGH, MEDIUM, or LOW
   - `event_type`: interface_status, security_event, etc.
   - `message_id`: LINK-3-UPDOWN, BGP-3-NOTIFICATION, etc.

### 3. Create Your First Visualization

1. Click hamburger menu (☰) → Analytics → Visualize Library
2. Click "Create visualization"
3. Select "Lens" or "Legacy" → "Vertical bar"
4. Choose index: `network-syslogs-*`
5. Configure:
   - Y-axis: Count
   - X-axis: Terms aggregation on `severity_category.keyword`
6. Click "Save" → Name: "Severity Distribution"

## Testing n8n Workflows

### 1. Import Workflows

1. Open http://localhost:5678
2. Login: admin / netlab2024
3. Click "Workflows" in left sidebar
4. Click "Import from File"
5. Select: `/Users/nirajbajpai/n8n/network-lab-automation/n8n/workflows/high-severity-alert.json`
6. Click "Import"
7. Repeat for `medium-severity-alert.json`

### 2. Activate Workflows

1. Open "High Severity Network Alert" workflow
2. Click toggle switch at top right to activate
3. Repeat for "Medium Severity Network Alert"

### 3. Test Webhook Manually

```bash
# Send a test HIGH severity alert
curl -X POST http://localhost:5678/webhook/high-severity-alert \
  -H "Content-Type: application/json" \
  -d '{
    "severity": "HIGH",
    "hostname": "test-router",
    "message_id": "LINK-3-UPDOWN",
    "facility": "LINK",
    "mnemonic": "UPDOWN",
    "message": "Interface GigabitEthernet0/1, changed state to down",
    "timestamp": "2024-01-15T10:23:45Z",
    "event_type": "interface_status",
    "interface": "GigabitEthernet0/1",
    "link_status": "down"
  }'

# Expected: HTTP 200 OK
```

### 4. Check Workflow Executions

1. In n8n, click "Executions" in left sidebar
2. You should see the execution from your test
3. Click on it to see the workflow execution details
4. Verify all nodes executed successfully

## Testing Grafana

### 1. Login to Grafana

1. Open http://localhost:3000
2. Login: admin / netlab2024
3. Grafana will prompt you to change password (optional for testing)

### 2. Verify Datasource

1. Click gear icon (⚙️) → Data sources
2. Click "Elasticsearch-Network-Logs"
3. Scroll down and click "Save & test"
4. Should show green "Data source is working"

### 3. Create Test Dashboard

1. Click "+" → Dashboard
2. Click "Add visualization"
3. Select "Elasticsearch-Network-Logs"
4. In query builder:
   - Metric: Count
   - Group by: Date Histogram
   - Field: @timestamp
5. Click "Apply"
6. You should see a time-series graph of your logs

## Performance Testing

### Test 1: Sustained Load

```bash
# Send test logs 10 times
for i in {1..10}; do
  echo "Iteration $i"
  ./send-test-logs.sh
  sleep 2
done

# Check final count
curl http://localhost:9200/network-syslogs-*/_count
# Should show 600 documents
```

### Test 2: Concurrent Sending

```bash
# Send from multiple processes simultaneously
./send-test-logs.sh &
./send-test-logs.sh &
./send-test-logs.sh &
wait

# Check count
curl http://localhost:9200/network-syslogs-*/_count
# Should show 180 documents
```

### Test 3: Query Performance

```bash
# Time a search query
time curl -s "http://localhost:9200/network-syslogs-*/_search?size=100" > /dev/null

# Should complete in < 1 second
```

## Expected Results Summary

### After Successful Testing You Should Have:

✅ All 5 Docker containers running and healthy
✅ 60 log entries indexed in Elasticsearch
✅ Logs visible in Kibana Discover
✅ Logs categorized by severity (18 HIGH, 20 MEDIUM, 22 LOW)
✅ Parsed fields visible (hostname, interface, event_type, etc.)
✅ n8n workflows imported and activated
✅ Webhook test successful
✅ Grafana datasource working
✅ Sub-second query response times

### Key Metrics to Verify:

| Metric | Expected Value | How to Check |
|--------|---------------|--------------|
| Total documents | 60 | `curl http://localhost:9200/network-syslogs-*/_count` |
| HIGH severity | 18 | Search in Kibana with `severity_category:HIGH` |
| MEDIUM severity | 20 | Search in Kibana with `severity_category:MEDIUM` |
| LOW severity | 22 | Search in Kibana with `severity_category:LOW` |
| Unique hostnames | 15+ | Aggregation in Kibana on `hostname.keyword` |
| Event types | 5+ | Aggregation on `event_type.keyword` |
| Query time | <500ms | Time curl commands |

## Troubleshooting

### Issue: Services Not Starting

```bash
# Check Docker resources
docker info | grep -i memory
# Ensure you have 4GB+ available

# Check logs for errors
docker-compose logs [service-name]

# Restart problematic service
docker-compose restart [service-name]
```

### Issue: No Logs Appearing in Elasticsearch

```bash
# Check Logstash is processing
docker-compose logs logstash | grep "pipelines running"

# Check Logstash listening on ports
docker exec netlab-logstash netstat -tuln | grep -E "514|5000"

# Manually test Logstash input
echo "test message" | nc -u localhost 5000

# Check Elasticsearch indices
curl http://localhost:9200/_cat/indices?v
```

### Issue: Kibana Not Loading

```bash
# Wait for Elasticsearch to be fully ready
curl http://localhost:9200/_cluster/health?wait_for_status=yellow&timeout=60s

# Restart Kibana
docker-compose restart kibana

# Check Kibana logs
docker-compose logs kibana | tail -50
```

### Issue: n8n Workflows Not Triggering

```bash
# Check n8n is running
curl http://localhost:5678/healthz

# Test webhook directly
curl -X POST http://localhost:5678/webhook/high-severity-alert \
  -H "Content-Type: application/json" \
  -d '{"test": "data"}'

# Check n8n logs
docker-compose logs n8n | tail -50

# Ensure workflow is activated in n8n UI
```

## Cleanup After Testing

```bash
# Stop all services
docker-compose down

# Stop and remove volumes (deletes all data)
docker-compose down -v

# Remove images (optional, frees space)
docker-compose down --rmi all
```

## Next Steps After Successful Testing

1. ✅ Take screenshots of:
   - Kibana with logs displayed
   - Grafana dashboard
   - n8n workflow execution
   - Elasticsearch query results

2. ✅ Document your results:
   - Note any issues encountered
   - Record performance metrics
   - Save interesting queries

3. ✅ Customize for your use:
   - Add more device patterns
   - Create custom dashboards
   - Expand n8n workflows
   - Connect real devices

4. ✅ Prepare for portfolio:
   - Create GitHub repository
   - Record demo video
   - Write blog post
   - Update resume

---

## Quick Test Checklist

- [ ] Docker Desktop running
- [ ] Navigate to project directory
- [ ] `docker-compose up -d`
- [ ] Wait 2-3 minutes
- [ ] `docker-compose ps` (all healthy)
- [ ] `cd tests/scripts`
- [ ] `./verify-setup.sh` (all green)
- [ ] `./send-test-logs.sh` (60 logs sent)
- [ ] `curl http://localhost:9200/network-syslogs-*/_count` (60 documents)
- [ ] Open Kibana (logs visible)
- [ ] Create index pattern
- [ ] Open Grafana (datasource working)
- [ ] Open n8n (import workflows)
- [ ] Test webhook (execution successful)

**Total time: ~10 minutes**

---

Good luck with your testing! 🚀
