# Network Lab Automation System

[![CI](https://github.com/nbajpai-code/network-lab-automation/actions/workflows/ci.yml/badge.svg)](https://github.com/nbajpai-code/network-lab-automation/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Docker](https://img.shields.io/badge/docker-ready-blue.svg)](https://www.docker.com/)
[![n8n](https://img.shields.io/badge/n8n-workflow-orange.svg)](https://n8n.io/)

Automated syslog processing and monitoring system for network devices with intelligent alerting and workflow automation. Built with the ELK stack (Elasticsearch, Logstash, Kibana), n8n workflow automation, and Grafana visualization.

## 🎯 Features

- **Real-time Syslog Collection**: Receive and process syslogs from routers, switches, and firewalls
- **Intelligent Severity Classification**: Automatic categorization into High/Medium/Low priority
- **Advanced Pattern Matching**: Cisco-specific patterns for interface events, protocol changes, security incidents
- **Interactive Dashboards**: Pre-configured Kibana and Grafana visualizations
- **Automated Alerting**: n8n workflows trigger on high-severity events
- **Workflow Automation**: Integrate with Slack, email, ticketing systems, or custom actions
- **Docker-based Deployment**: Single command to start the entire stack
- **Production-Ready**: Health checks, logging, and monitoring built-in

## 🏗️ Architecture

```
Network Devices (Routers/Switches/Firewalls)
    │
    ├─→ Syslog (UDP 514 / TCP 514)
    │
    ↓
Logstash (Processing & Filtering)
    │
    ├─→ Pattern Matching (Cisco/Generic)
    ├─→ Severity Classification
    ├─→ Field Extraction
    │
    ↓
Elasticsearch (Storage & Indexing)
    │
    ├─→ Kibana (Visualization & Discovery)
    ├─→ Grafana (Dashboards & Alerting)
    │
    ↓
n8n (Workflow Automation)
    │
    ├─→ High Severity → Immediate Alerts
    ├─→ Medium Severity → Aggregated Reports
    └─→ Actions: Slack/Email/Tickets/Remediation
```

## 📋 Prerequisites

- Docker (20.10+)
- Docker Compose (1.29+)
- 4GB RAM minimum (8GB recommended)
- 10GB disk space
- Network connectivity to your devices

## 🚀 Quick Start

### 1. Clone and Start

```bash
cd network-lab-automation
docker-compose up -d
```

### 2. Verify Setup

```bash
cd tests/scripts
./verify-setup.sh
```

### 3. Send Test Logs

```bash
./send-test-logs.sh
```

### 4. Access Dashboards

- **Kibana**: http://localhost:5601
- **Grafana**: http://localhost:3000 (admin/netlab2024)
- **n8n**: http://localhost:5678 (admin/netlab2024)
- **Elasticsearch**: http://localhost:9200

## 📊 What Gets Monitored

### High Severity (Immediate Alert)
- Interface down events
- BGP/OSPF neighbor failures
- Hardware failures (PSU, fans, temperature)
- Security violations (port security, authentication failures)
- Stack member failures
- Critical system errors

### Medium Severity (Aggregated Alert)
- Protocol state changes (OSPF, EIGRP, HSRP)
- Configuration changes
- STP topology changes
- Memory/CPU warnings
- NAT pool exhaustion
- VTP domain issues

### Low Severity (Logged Only)
- CDP/LLDP neighbor information
- Normal interface state changes
- ACL permit matches
- System restarts
- AAA session events

## 🔧 Configuration

### Configure Your Network Devices

**Cisco IOS/IOS-XE:**
```
logging host <server-ip>
logging trap informational
logging facility local5
```

**Cisco NX-OS:**
```
logging server <server-ip> 5 use-vrf management
```

**Juniper JunOS:**
```
set system syslog host <server-ip> any info
```

### Customize Logstash Pipeline

Edit `logstash/pipeline/syslog-pipeline.conf` to:
- Add custom patterns
- Modify severity thresholds
- Add new event types
- Configure additional outputs

### Customize n8n Workflows

1. Access n8n at http://localhost:5678
2. Import workflows from `n8n/workflows/`
3. Configure webhook URLs
4. Add notification integrations:
   - Slack
   - Microsoft Teams
   - Email (SMTP)
   - Jira/ServiceNow
   - Custom HTTP endpoints

## 📈 Creating Dashboards

### Kibana Dashboard Creation

1. Go to http://localhost:5601
2. Navigate to **Management → Stack Management → Index Patterns**
3. Create index pattern: `network-syslogs-*`
4. Set time field: `@timestamp`
5. Go to **Dashboard** → **Create dashboard**
6. Add visualizations:
   - Time series of events by severity
   - Top devices generating logs
   - Interface status changes
   - Security events map
   - Protocol events breakdown

### Grafana Dashboard

1. Go to http://localhost:3000
2. Datasource is pre-configured (Elasticsearch-Network-Logs)
3. Create new dashboard
4. Add panels with queries like:
   - Count of HIGH severity logs
   - Interface down events over time
   - Top 10 devices by error count
   - BGP/OSPF neighbor changes

## 🧪 Testing

### Run All Tests

```bash
cd tests/scripts
./send-test-logs.sh localhost 5000
```

This sends 60+ sample syslog messages covering:
- Interface events (up/down)
- Protocol changes (BGP, OSPF, EIGRP)
- Security events
- Hardware failures
- Configuration changes

### Verify Results

```bash
# Check Elasticsearch indices
curl http://localhost:9200/network-syslogs-*/_count

# View recent logs
curl http://localhost:9200/network-syslogs-*/_search?size=10&sort=@timestamp:desc

# Check n8n executions
# Go to http://localhost:5678/executions
```

## 📁 Project Structure

```
network-lab-automation/
├── docker-compose.yml              # Main orchestration file
├── README.md                        # This file
├── TROUBLESHOOTING.md              # Complete troubleshooting guide
├── DASHBOARD_SETUP.md              # Dashboard import instructions
├── QUICK_START.md                  # 5-minute quick start guide
├── logstash/
│   ├── pipeline/
│   │   └── syslog-pipeline.conf   # Main processing pipeline
│   └── patterns/
│       └── cisco-patterns          # Cisco-specific grok patterns
├── kibana/
│   ├── kibana.yml                  # Kibana configuration
│   └── dashboards/                 # Pre-built dashboards (export)
├── grafana/
│   ├── datasources/                # Datasource configurations
│   │   └── elasticsearch.yml
│   └── dashboards/                 # Dashboard definitions
├── n8n/
│   └── workflows/                  # Workflow templates
│       ├── high-severity-alert.json
│       └── medium-severity-alert.json
├── elasticsearch/                  # ES configuration (if needed)
└── tests/
    ├── sample-logs/
    │   └── cisco-router-samples.log # 60+ test messages
    └── scripts/
        ├── send-test-logs.sh       # Send test syslogs
        └── verify-setup.sh         # Verify installation
```

## 🎓 Use Cases

1. **Network Operations Center (NOC)**
   - Real-time monitoring of network infrastructure
   - Automatic ticket creation for critical events
   - Performance trending and capacity planning

2. **Security Operations**
   - Track authentication failures
   - Monitor ACL violations
   - Detect port security violations

3. **Compliance & Auditing**
   - Configuration change tracking
   - Access logging
   - Historical event analysis

4. **Capacity Planning**
   - Interface utilization trends
   - Memory/CPU usage patterns
   - Growth projections

## 🔍 Troubleshooting

**📖 See [TROUBLESHOOTING.md](TROUBLESHOOTING.md) for comprehensive troubleshooting guide.**

This document includes detailed solutions for:
- Docker and container issues
- Kibana configuration errors
- Grafana datasource problems
- **Grafana 12.x index pattern requirements** (breaking change)
- Browser compatibility issues
- Timezone and time range problems
- Complete diagnostic commands and resolution steps

### Quick Checks

```bash
# Check all services running
docker-compose ps

# Check Logstash is receiving data
docker logs netlab-logstash --tail 50

# Check Elasticsearch health
curl http://localhost:9200/_cluster/health

# Verify data exists
curl http://localhost:9200/network-syslogs-*/_count

# Check Grafana logs for errors
docker-compose logs grafana | grep -i error
```

### Common Issues

**Dashboard shows no data:**
- **For Grafana 12.x**: Ensure index pattern is `[network-syslogs-]YYYY.MM.DD` not `network-syslogs-*`
- Check time range includes your data timestamps
- Verify datasource UID matches in dashboard JSON

**Services won't start:**
- Ensure Docker Desktop is running
- Check port conflicts: `lsof -i :5601,3000,9200,5678`
- Review logs: `docker-compose logs [service-name]`

**Browser issues:**
- Use Chrome instead of Safari (Safari enforces HTTPS)
- Clear browser cache
- Try incognito/private mode

## 📊 Performance Metrics

Expected performance on a 4GB RAM system:
- **Log Processing Rate**: 1,000-5,000 events/second
- **Search Response Time**: < 500ms for typical queries
- **Storage**: ~50MB per 100,000 events
- **Retention**: Configure in Elasticsearch ILM policies

## 🔐 Security Considerations

1. **Change Default Passwords**
   - Update n8n credentials in docker-compose.yml
   - Update Grafana password on first login

2. **Network Security**
   - Use firewall rules to restrict syslog sources
   - Consider TLS for production deployments
   - Implement VPN for remote access

3. **Data Retention**
   - Configure Elasticsearch Index Lifecycle Management
   - Set up automated backups
   - Implement GDPR/compliance requirements

## 🚀 Production Deployment

### For Production Use:

1. **Enable Security**
   - Enable Elasticsearch X-Pack security
   - Configure TLS/SSL
   - Implement RBAC

2. **Scaling**
   - Use Elasticsearch cluster (3+ nodes)
   - Multiple Logstash instances
   - Load balancer for syslog ingestion

3. **Monitoring**
   - Enable Elasticsearch monitoring
   - Set up alerting for system health
   - Configure backup strategies

4. **High Availability**
   - Redis for Logstash buffering
   - Elasticsearch replica shards
   - Multiple Logstash workers

## 📝 Customization Guide

### Adding Support for New Devices

1. Create custom grok patterns in `logstash/patterns/`
2. Update `logstash/pipeline/syslog-pipeline.conf`
3. Add device-specific severity rules
4. Test with sample logs

### Integrating with ITSM Tools

Example n8n integrations available:
- ServiceNow incident creation
- Jira ticket automation
- PagerDuty alerts
- Webhook to custom systems

## 🤝 Contributing

This project is designed for personal use and resume demonstration, but suggestions are welcome:
1. Test the setup
2. Document issues
3. Suggest improvements
4. Share your custom patterns

## 📄 License

MIT License - Feel free to use this for learning, personal projects, or professional work.

## 👤 Author

Created as a demonstration of network automation, log processing, and workflow orchestration skills.

**Technologies**: Docker, ELK Stack, n8n, Grafana, Cisco IOS, Python/Bash scripting

## 🔗 Resources

- [n8n Documentation](https://docs.n8n.io/)
- [Elasticsearch Guide](https://www.elastic.co/guide/en/elasticsearch/reference/current/index.html)
- [Logstash Documentation](https://www.elastic.co/guide/en/logstash/current/index.html)
- [Kibana Guide](https://www.elastic.co/guide/en/kibana/current/index.html)
- [Grafana Documentation](https://grafana.com/docs/)
- [Cisco Syslog Messages](https://www.cisco.com/c/en/us/support/docs/switches/catalyst-6500-series-switches/12099-syslogmessages.html)

## 📞 Support

For issues or questions about this project, please check:
1. The troubleshooting section above
2. Docker logs: `docker-compose logs [service-name]`
3. Individual service documentation

---

**⭐ Star this project if you find it useful for your network automation journey!**
