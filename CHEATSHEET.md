# Network Lab Automation - Quick Reference

## 🚀 Essential Commands

### Start/Stop

```bash
# Start all services
docker-compose up -d

# Stop all services
docker-compose down

# Stop and remove data
docker-compose down -v

# Restart single service
docker-compose restart logstash
```

### Monitoring

```bash
# View logs (all services)
docker-compose logs -f

# View specific service
docker-compose logs -f elasticsearch

# Check service status
docker-compose ps

# Check resource usage
docker stats
```

### Testing

```bash
# Run verification
cd tests/scripts && ./verify-setup.sh

# Send test logs
cd tests/scripts && ./send-test-logs.sh

# Send to remote host
./send-test-logs.sh 192.168.1.100 514
```

## 🔗 Access URLs

| Service | URL | Credentials |
|---------|-----|-------------|
| Kibana | http://localhost:5601 | - |
| Grafana | http://localhost:3000 | admin / netlab2024 |
| n8n | http://localhost:5678 | admin / netlab2024 |
| Elasticsearch | http://localhost:9200 | - |

## 📊 Elasticsearch Queries

```bash
# Cluster health
curl http://localhost:9200/_cluster/health?pretty

# List indices
curl http://localhost:9200/_cat/indices?v

# Count documents
curl http://localhost:9200/network-syslogs-*/_count

# Recent logs (last 5)
curl http://localhost:9200/network-syslogs-*/_search?size=5&sort=@timestamp:desc

# High severity logs
curl -X GET "http://localhost:9200/network-syslogs-*/_search" -H 'Content-Type: application/json' -d'
{
  "query": {
    "match": { "severity_category": "HIGH" }
  }
}'

# Logs from specific device
curl -X GET "http://localhost:9200/network-syslogs-*/_search" -H 'Content-Type: application/json' -d'
{
  "query": {
    "match": { "hostname": "router1.lab.local" }
  }
}'

# Interface down events
curl -X GET "http://localhost:9200/network-syslogs-*/_search" -H 'Content-Type: application/json' -d'
{
  "query": {
    "bool": {
      "must": [
        { "match": { "event_type": "interface_status" }},
        { "match": { "link_status": "down" }}
      ]
    }
  }
}'
```

## 🔧 Device Configuration

### Cisco IOS/IOS-XE

```cisco
! Basic syslog
logging host 192.168.1.100
logging trap informational
logging facility local5

! With timestamp
service timestamps log datetime msec

! Source interface
logging source-interface Loopback0

! Verify
show logging
```

### Cisco NX-OS

```cisco
logging server 192.168.1.100 5 use-vrf management
logging timestamp milliseconds
logging monitor 6
```

### Juniper JunOS

```junos
set system syslog host 192.168.1.100 any info
set system syslog host 192.168.1.100 facility-override local5
```

### Arista EOS

```
logging host 192.168.1.100
logging facility local5
logging format timestamp traditional
```

## 🎯 Severity Levels

| Level | Cisco | Description | Category |
|-------|-------|-------------|----------|
| 0 | Emergency | System unusable | HIGH |
| 1 | Alert | Immediate action needed | HIGH |
| 2 | Critical | Critical conditions | HIGH |
| 3 | Error | Error conditions | MEDIUM |
| 4 | Warning | Warning conditions | MEDIUM |
| 5 | Notice | Normal but significant | LOW |
| 6 | Informational | Informational messages | LOW |
| 7 | Debug | Debug messages | LOW |

## 🔍 Common Grok Patterns

```
# Cisco Interface
%{CISCO_INTERFACE:interface}

# IP Address
%{IP:source_ip}

# Cisco Message ID
%{CISCO_MESSAGE_ID:message_id}

# MAC Address
%{CISCOMAC:mac_address}

# Full Cisco Syslog
%{CISCO_SYSLOG}
```

## 📝 Index Patterns

```
# Current day
network-syslogs-2024.01.15

# All indices
network-syslogs-*

# Date range (in Kibana)
network-syslogs-2024.01.*
```

## 🎨 Kibana Quick Actions

### Create Visualization

1. Visualize Library → Create
2. Choose type (Line, Bar, Pie, etc.)
3. Select index: `network-syslogs-*`
4. Configure metrics and buckets
5. Save

### Create Dashboard

1. Dashboard → Create
2. Add visualizations
3. Arrange panels
4. Set time range
5. Save

### Search Syntax

```
# Simple search
severity_category:HIGH

# Multiple terms
severity_category:HIGH AND hostname:router1*

# Wildcards
hostname:router* AND event_type:interface*

# Date range
@timestamp:[now-1h TO now]

# Exists
_exists_:interface

# Does not exist
NOT _exists_:geoip
```

## 🔔 n8n Webhook URLs

```
# High severity alerts
http://localhost:5678/webhook/high-severity-alert

# Medium severity alerts
http://localhost:5678/webhook/medium-severity-alert

# Test webhook
curl -X POST http://localhost:5678/webhook/high-severity-alert \
  -H "Content-Type: application/json" \
  -d '{"severity":"HIGH","hostname":"test","message":"test"}'
```

## 🗑️ Maintenance Commands

```bash
# Delete indices older than 30 days
curl -X DELETE "http://localhost:9200/network-syslogs-$(date -d '30 days ago' +%Y.%m.%d)"

# Delete specific index
curl -X DELETE "http://localhost:9200/network-syslogs-2024.01.01"

# Optimize indices
curl -X POST "http://localhost:9200/network-syslogs-*/_forcemerge?max_num_segments=1"

# Clear cache
curl -X POST "http://localhost:9200/network-syslogs-*/_cache/clear"

# Refresh index
curl -X POST "http://localhost:9200/network-syslogs-*/_refresh"
```

## 🐛 Troubleshooting

### Logstash Not Processing

```bash
# Check if listening
netstat -an | grep 514

# Test connectivity
nc -zvu localhost 514

# View pipeline stats
curl http://localhost:9600/_node/stats/pipelines?pretty

# Reload config
docker-compose restart logstash
```

### Elasticsearch Issues

```bash
# Check cluster health
curl http://localhost:9200/_cluster/health?pretty

# Check node info
curl http://localhost:9200/_cat/nodes?v

# Check thread pools
curl http://localhost:9200/_cat/thread_pool?v

# Check pending tasks
curl http://localhost:9200/_cluster/pending_tasks?pretty
```

### Kibana Not Loading

```bash
# Check Kibana status
curl http://localhost:5601/api/status

# Check logs
docker-compose logs kibana | tail -50

# Restart
docker-compose restart kibana
```

## 📊 Performance Tuning

### Logstash

```yaml
# In docker-compose.yml
environment:
  - "LS_JAVA_OPTS=-Xmx1g -Xms1g"
  - pipeline.workers: 4
  - pipeline.batch.size: 125
```

### Elasticsearch

```yaml
# In docker-compose.yml
environment:
  - "ES_JAVA_OPTS=-Xms2g -Xmx2g"
  - indices.memory.index_buffer_size: 30%
```

## 🔐 Security Hardening

```bash
# Change default passwords in docker-compose.yml
- N8N_BASIC_AUTH_PASSWORD=<strong-password>
- GF_SECURITY_ADMIN_PASSWORD=<strong-password>

# Enable Elasticsearch security
- xpack.security.enabled=true

# Add firewall rules
sudo ufw allow from 192.168.1.0/24 to any port 514 proto udp
```

## 📈 Monitoring Metrics

```bash
# Logstash metrics
curl http://localhost:9600/_node/stats?pretty

# Elasticsearch indices stats
curl http://localhost:9200/_stats?pretty

# Document count by index
curl http://localhost:9200/_cat/count/network-syslogs-*?v
```

## 🎓 Learning Resources

- **Grok Patterns**: https://github.com/elastic/logstash/blob/main/patterns/grok-patterns
- **Kibana Query Language**: https://www.elastic.co/guide/en/kibana/current/kuery-query.html
- **n8n Workflows**: https://docs.n8n.io/workflows/
- **Cisco Syslog Messages**: https://www.cisco.com/c/en/us/support/docs/switches/catalyst-6500-series-switches/12099-syslogmessages.html

## 💡 Pro Tips

1. **Use filters** instead of queries in Kibana for better performance
2. **Set refresh interval** to 5-10 seconds for dashboards
3. **Create index templates** for consistent field mappings
4. **Use ILM policies** for automatic index lifecycle management
5. **Monitor disk space** - logs can grow quickly
6. **Backup Kibana objects** regularly (dashboards, visualizations)
7. **Test workflows** before production use
8. **Document custom patterns** in your organization

---

**📚 For more details, see:**
- README.md - Full documentation
- QUICK_START.md - Getting started guide
- docs/architecture.md - System architecture

**🆘 Need help?** Run `./tests/scripts/verify-setup.sh` to diagnose issues
