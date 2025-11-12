# Quick Start Guide - Network Lab Automation

Get up and running in 5 minutes!

## Prerequisites Check

```bash
# Check Docker
docker --version
# Should show: Docker version 20.10+

# Check Docker Compose
docker-compose --version
# Should show: docker-compose version 1.29+

# Check available disk space
df -h .
# Should have at least 10GB free
```

## Step-by-Step Setup

### 1. Start the Stack (2 minutes)

```bash
cd network-lab-automation
docker-compose up -d
```

Expected output:
```
Creating network netlab ... done
Creating netlab-elasticsearch ... done
Creating netlab-logstash ... done
Creating netlab-kibana ... done
Creating netlab-n8n ... done
Creating netlab-grafana ... done
```

### 2. Wait for Services to Start (2-3 minutes)

```bash
# Watch the logs
docker-compose logs -f

# Or check status
docker-compose ps
```

All services should show "healthy" status. Press Ctrl+C to exit logs.

### 3. Verify Setup (30 seconds)

```bash
cd tests/scripts
./verify-setup.sh
```

You should see green checkmarks ✓ for all services.

### 4. Send Test Data (1 minute)

```bash
./send-test-logs.sh
```

This will send 60+ sample syslog messages to the system.

### 5. View Results (Immediately)

Open your browser to:

**Kibana** (Primary Dashboard)
- URL: http://localhost:5601
- Action: Go to "Discover" to see logs
- Create Index Pattern: `network-syslogs-*` with time field `@timestamp`

**Grafana** (Alternative Visualization)
- URL: http://localhost:3000
- Login: admin / netlab2024
- Datasource is already configured

**n8n** (Workflow Automation)
- URL: http://localhost:5678
- Login: admin / netlab2024
- Import workflows from `n8n/workflows/`

## What You Should See

### In Kibana Discover:
- 60+ documents indexed
- Various severity levels (HIGH, MEDIUM, LOW)
- Different event types (interface_status, protocol_event, security_event)
- Parsed fields: hostname, interface, severity_category, message_id

### In Elasticsearch:
```bash
# Check document count
curl http://localhost:9200/network-syslogs-*/_count

# Should return something like:
# {"count":60,"_shards":{"total":1,"successful":1,"skipped":0,"failed":0}}
```

## Creating Your First Dashboard

### In Kibana:

1. **Create Index Pattern** (if not done)
   - Go to: Management → Stack Management → Index Patterns
   - Click: Create index pattern
   - Pattern: `network-syslogs-*`
   - Time field: `@timestamp`
   - Click: Create

2. **Create Visualizations**

   **Visualization 1: Events Over Time**
   - Go to: Visualize Library → Create visualization
   - Type: Line
   - Index: network-syslogs-*
   - Y-axis: Count
   - X-axis: @timestamp
   - Save as: "Events Timeline"

   **Visualization 2: Severity Breakdown**
   - Type: Pie chart
   - Bucket: Terms aggregation on `severity_category.keyword`
   - Save as: "Severity Distribution"

   **Visualization 3: Top Devices**
   - Type: Bar chart (horizontal)
   - Y-axis: Terms on `hostname.keyword`
   - X-axis: Count
   - Save as: "Top Devices by Log Count"

   **Visualization 4: Event Types**
   - Type: Tag cloud
   - Bucket: Terms on `event_type.keyword`
   - Save as: "Event Types"

3. **Create Dashboard**
   - Go to: Dashboard → Create dashboard
   - Add all 4 visualizations
   - Arrange them on the grid
   - Save as: "Network Monitoring Overview"

### In Grafana:

1. **Create Dashboard**
   - Click: + → Dashboard
   - Add panel

2. **Panel 1: High Severity Count**
   ```
   Query:
   Index: network-syslogs-*
   Metric: Count
   Group by: @timestamp
   Filter: severity_category.keyword = "HIGH"
   ```

3. **Panel 2: Devices Table**
   ```
   Query:
   Index: network-syslogs-*
   Metric: Count
   Group by: hostname.keyword
   Format: Table
   ```

## Setting Up n8n Workflows

### 1. Import Workflows

1. Go to http://localhost:5678
2. Login: admin / netlab2024
3. Click: Workflows → Import from File
4. Navigate to: `n8n/workflows/high-severity-alert.json`
5. Click: Import
6. Repeat for `medium-severity-alert.json`

### 2. Activate Workflows

1. Open "High Severity Network Alert" workflow
2. Click: Active toggle (top right)
3. Repeat for "Medium Severity Network Alert"

### 3. Test Webhooks

```bash
# Test high severity webhook
curl -X POST http://localhost:5678/webhook/high-severity-alert \
  -H "Content-Type: application/json" \
  -d '{
    "severity": "HIGH",
    "hostname": "test-router",
    "message_id": "LINK-3-UPDOWN",
    "message": "Interface down",
    "timestamp": "2024-01-15T10:23:45Z"
  }'
```

Check n8n executions to see the workflow ran.

## Connecting Real Network Devices

### Cisco IOS Configuration

```cisco
! Basic syslog configuration
logging host 192.168.1.100
logging trap informational
logging facility local5
logging source-interface Loopback0

! Optional: Timestamp format
service timestamps log datetime msec
```

Replace `192.168.1.100` with your server's IP address.

### Testing from Network Device

```cisco
! Generate a test log
configure terminal
interface GigabitEthernet0/0
shutdown
no shutdown
exit
exit

! Check logging
show logging
```

You should see logs appear in Kibana immediately.

## Troubleshooting

### Services Won't Start

```bash
# Check logs
docker-compose logs elasticsearch
docker-compose logs logstash

# Common issue: Not enough memory
# Solution: Increase Docker memory to 4GB+ in Docker Desktop settings
```

### No Logs Appearing

```bash
# 1. Check Logstash is receiving logs
docker-compose logs logstash | tail -20

# 2. Check Elasticsearch indices
curl http://localhost:9200/_cat/indices?v

# 3. Test connectivity
nc -zvu <server-ip> 514

# 4. Verify firewall allows UDP 514
```

### Kibana Won't Load

```bash
# Wait for Elasticsearch
curl http://localhost:9200/_cluster/health

# Should show "status": "green" or "yellow"
# If red, restart:
docker-compose restart elasticsearch
sleep 30
docker-compose restart kibana
```

### High Memory Usage

```bash
# Check resource usage
docker stats

# Reduce Elasticsearch heap (edit docker-compose.yml):
# ES_JAVA_OPTS=-Xms256m -Xmx256m

# Restart
docker-compose down
docker-compose up -d
```

## Next Steps

1. **Customize Logstash Patterns**
   - Edit: `logstash/patterns/cisco-patterns`
   - Add patterns for your specific devices
   - Restart Logstash: `docker-compose restart logstash`

2. **Configure Alerting**
   - Customize n8n workflows
   - Add Slack/Teams/Email notifications
   - Set up automated tickets

3. **Create More Dashboards**
   - Interface status tracking
   - Security event monitoring
   - Performance metrics
   - Compliance reports

4. **Implement Retention Policies**
   - Configure Elasticsearch ILM
   - Set up automated backups
   - Archive old data

5. **Scale the System**
   - Add more Logstash instances
   - Configure Elasticsearch cluster
   - Set up load balancing

## Useful Commands

```bash
# View all logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f logstash

# Restart a service
docker-compose restart kibana

# Stop all services
docker-compose down

# Stop and remove volumes (WARNING: deletes all data)
docker-compose down -v

# Check Elasticsearch health
curl http://localhost:9200/_cluster/health?pretty

# List all indices
curl http://localhost:9200/_cat/indices?v

# Count documents in index
curl http://localhost:9200/network-syslogs-*/_count

# Search recent logs
curl http://localhost:9200/network-syslogs-*/_search?size=5&sort=@timestamp:desc

# Delete old indices (older than 30 days)
curl -X DELETE http://localhost:9200/network-syslogs-$(date -d '30 days ago' +%Y.%m.%d)
```

## Performance Tips

1. **Index Management**
   - Use date-based indices (already configured)
   - Delete old indices regularly
   - Use ILM for automatic lifecycle

2. **Query Optimization**
   - Use filters instead of queries when possible
   - Limit time ranges in dashboards
   - Use aggregations carefully

3. **Resource Allocation**
   - Elasticsearch: 50% of RAM (max 32GB)
   - Logstash: 1-2GB heap
   - Kibana: 1GB RAM
   - Leave RAM for OS cache

## Getting Help

- Check logs: `docker-compose logs [service]`
- View architecture: `docs/architecture.md`
- Read README: `README.md`
- Test setup: `tests/scripts/verify-setup.sh`

## Success Checklist

- [ ] All Docker containers running
- [ ] All services healthy
- [ ] Test logs sent successfully
- [ ] Kibana shows documents
- [ ] Index pattern created
- [ ] n8n workflows imported
- [ ] First dashboard created
- [ ] Network device configured
- [ ] Real logs appearing

---

**🎉 Congratulations! Your Network Lab Automation system is ready!**

Now you can monitor your network infrastructure in real-time, receive intelligent alerts, and automate your incident response workflows.
