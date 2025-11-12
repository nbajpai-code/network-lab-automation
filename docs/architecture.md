# Network Lab Automation - Architecture

## System Overview

The Network Lab Automation system is designed as a distributed, scalable log processing pipeline that ingests, processes, stores, and acts on syslog messages from network devices.

## High-Level Architecture

```mermaid
graph TB
    subgraph "Network Infrastructure"
        R1[Router 1]
        R2[Router 2]
        SW1[Switch 1]
        SW2[Switch 2]
        FW[Firewall]
    end

    subgraph "Ingestion Layer"
        LS[Logstash<br/>UDP:514, TCP:514]
    end

    subgraph "Processing Layer"
        LS --> |Parse & Filter| PROC[Pattern Matching<br/>Severity Classification<br/>Field Extraction]
    end

    subgraph "Storage Layer"
        PROC --> ES[(Elasticsearch<br/>Indexed Storage)]
    end

    subgraph "Visualization Layer"
        ES --> KB[Kibana<br/>:5601]
        ES --> GF[Grafana<br/>:3000]
    end

    subgraph "Automation Layer"
        PROC --> |Webhooks| N8N[n8n Workflows<br/>:5678]
        N8N --> ACT1[Slack/Teams]
        N8N --> ACT2[Email Alerts]
        N8N --> ACT3[Ticketing]
        N8N --> ACT4[Auto-Remediation]
    end

    R1 --> |Syslog| LS
    R2 --> |Syslog| LS
    SW1 --> |Syslog| LS
    SW2 --> |Syslog| LS
    FW --> |Syslog| LS

    style LS fill:#f9f,stroke:#333,stroke-width:2px
    style ES fill:#9cf,stroke:#333,stroke-width:2px
    style N8N fill:#fc9,stroke:#333,stroke-width:2px
```

## Data Flow Architecture

```mermaid
sequenceDiagram
    participant Device as Network Device
    participant Logstash
    participant ES as Elasticsearch
    participant Kibana
    participant n8n
    participant Alert as Alert System

    Device->>Logstash: Syslog Message (UDP/TCP)
    activate Logstash

    Logstash->>Logstash: Parse with Grok Patterns
    Logstash->>Logstash: Extract Fields
    Logstash->>Logstash: Classify Severity

    alt High Severity
        Logstash->>n8n: Webhook (Immediate)
        n8n->>Alert: Send Alert
    else Medium Severity
        Logstash->>n8n: Webhook (Aggregated)
    end

    Logstash->>ES: Index Document
    deactivate Logstash

    ES->>Kibana: Query Results
    Kibana->>Kibana: Visualize Data

    Note over ES,Kibana: Real-time dashboards<br/>and searches
```

## Component Architecture

### 1. Logstash Pipeline

```mermaid
graph LR
    subgraph "Input Stage"
        UDP[UDP :514]
        TCP[TCP :514]
        TEST[Test Port :5000]
    end

    subgraph "Filter Stage"
        GROK[Grok Parsing]
        SEV[Severity Classification]
        ENRICH[Field Enrichment]
        GEOIP[GeoIP Lookup]
    end

    subgraph "Output Stage"
        ES_OUT[Elasticsearch]
        N8N_HIGH[n8n High Severity]
        N8N_MED[n8n Medium Severity]
        STDOUT[Console Debug]
    end

    UDP --> GROK
    TCP --> GROK
    TEST --> GROK

    GROK --> SEV
    SEV --> ENRICH
    ENRICH --> GEOIP

    GEOIP --> ES_OUT
    GEOIP --> N8N_HIGH
    GEOIP --> N8N_MED
    GEOIP --> STDOUT
```

### 2. Severity Classification Logic

```mermaid
flowchart TD
    START[Syslog Message] --> PARSE{Parse Message}
    PARSE -->|Success| EXTRACT[Extract Severity Level]
    PARSE -->|Failure| LOW[Classify as LOW]

    EXTRACT --> CHECK_LEVEL{Check Level}
    CHECK_LEVEL -->|0-2<br/>Emergency/Alert/Critical| HIGH[HIGH Severity]
    CHECK_LEVEL -->|3-4<br/>Error/Warning| MEDIUM[MEDIUM Severity]
    CHECK_LEVEL -->|5-7<br/>Notice/Info/Debug| LOW

    HIGH --> CHECK_KEYWORDS{Contains Critical<br/>Keywords?}
    CHECK_KEYWORDS -->|down, fail, critical| CONFIRM_HIGH[Confirm HIGH]
    CHECK_KEYWORDS -->|No| MEDIUM

    CONFIRM_HIGH --> WEBHOOK_HIGH[Trigger n8n<br/>High Severity Webhook]
    MEDIUM --> WEBHOOK_MED[Trigger n8n<br/>Medium Severity Webhook]
    LOW --> STORE[Store Only]

    WEBHOOK_HIGH --> ES[Index in Elasticsearch]
    WEBHOOK_MED --> ES
    STORE --> ES
```

### 3. n8n Workflow Architecture

```mermaid
graph TB
    subgraph "High Severity Workflow"
        WH1[Webhook Trigger] --> FILTER1{Filter Critical}
        FILTER1 -->|Is HIGH| FORMAT1[Format Alert]
        FORMAT1 --> PARALLEL1{Parallel Actions}
        PARALLEL1 --> NOTIFY1[Send Notification]
        PARALLEL1 --> TICKET1[Create Ticket]
        PARALLEL1 --> STORE1[Store Alert Data]
    end

    subgraph "Medium Severity Workflow"
        WH2[Webhook Trigger] --> FORMAT2[Format Alert]
        FORMAT2 --> AGG[Aggregate<br/>60 seconds]
        AGG --> NOTIFY2[Batch Notification]
    end

    subgraph "Scheduled Reports"
        SCHED[Schedule: Daily] --> QUERY[Query ES Statistics]
        QUERY --> REPORT[Generate Report]
        REPORT --> EMAIL[Email Report]
        REPORT --> ARCHIVE[Archive Report]
    end
```

## Data Model

### Elasticsearch Document Structure

```json
{
  "@timestamp": "2024-01-15T10:23:45.000Z",
  "hostname": "router1.lab.local",
  "message_id": "LINK-3-UPDOWN",
  "facility": "LINK",
  "severity_level": 3,
  "severity_category": "HIGH",
  "mnemonic": "UPDOWN",
  "cisco_message": "Interface GigabitEthernet0/1, changed state to down",
  "interface": "GigabitEthernet0/1",
  "link_status": "down",
  "event_type": "interface_status",
  "source_ip": "192.168.1.1",
  "geoip": {
    "location": { "lat": 37.4, "lon": -122.1 },
    "country_name": "United States"
  },
  "log_source": "network_device",
  "tags": ["network", "syslog", "critical", "high_priority"]
}
```

## Network Diagram

```mermaid
graph TB
    subgraph "Public Cloud / Data Center"
        subgraph "Docker Host"
            subgraph "netlab Network (172.25.0.0/16)"
                LS[Logstash<br/>172.25.0.2<br/>:514, :5000]
                ES[Elasticsearch<br/>172.25.0.3<br/>:9200, :9300]
                KB[Kibana<br/>172.25.0.4<br/>:5601]
                N8N[n8n<br/>172.25.0.5<br/>:5678]
                GF[Grafana<br/>172.25.0.6<br/>:3000]
            end
        end

        LB[Load Balancer<br/>Public IP]
    end

    subgraph "Corporate Network"
        R1[Core Router]
        R2[Distribution Router]
        SW1[Access Switch]
        FW[Firewall]
    end

    R1 -.->|Syslog UDP:514| LS
    R2 -.->|Syslog UDP:514| LS
    SW1 -.->|Syslog UDP:514| LS
    FW -.->|Syslog UDP:514| LS

    LB --> KB
    LB --> N8N
    LB --> GF

    LS <--> ES
    KB <--> ES
    GF <--> ES
    N8N --> |Query| ES
```

## Scalability Architecture

### Single Node (Development/Small Network)

```
Resources:
- 4GB RAM
- 2 CPU cores
- 20GB storage
- Handles: ~1,000 events/sec
- Devices: Up to 50
```

### Production Cluster (Medium Network)

```mermaid
graph TB
    subgraph "Ingestion Tier"
        LS1[Logstash 1]
        LS2[Logstash 2]
        LS3[Logstash 3]
        HAP[HAProxy/LB]
    end

    subgraph "Storage Tier"
        ES1[ES Master 1]
        ES2[ES Master 2]
        ES3[ES Master 3]
        ESD1[ES Data 1]
        ESD2[ES Data 2]
        ESD3[ES Data 3]
    end

    subgraph "Application Tier"
        KB1[Kibana 1]
        KB2[Kibana 2]
        N8N1[n8n 1]
        N8N2[n8n 2]
    end

    HAP --> LS1
    HAP --> LS2
    HAP --> LS3

    LS1 --> ES1
    LS2 --> ES2
    LS3 --> ES3

    ES1 <--> ES2
    ES2 <--> ES3
    ES3 <--> ES1

    ES1 --> ESD1
    ES2 --> ESD2
    ES3 --> ESD3

    KB1 --> ES1
    KB2 --> ES2
    N8N1 --> ES1
    N8N2 --> ES2
```

```
Resources:
- 32GB RAM per node
- 8 CPU cores per node
- 500GB storage per data node
- Handles: ~50,000 events/sec
- Devices: 1,000+
```

## Security Architecture

```mermaid
graph TB
    subgraph "External Network"
        DEV[Network Devices]
    end

    subgraph "DMZ"
        FW1[Firewall]
        LS_DMZ[Logstash<br/>Syslog Receiver]
    end

    subgraph "Internal Network"
        subgraph "Processing Zone"
            ES_INT[Elasticsearch Cluster]
            LS_PROC[Logstash Processors]
        end

        subgraph "Application Zone"
            KB_INT[Kibana + Auth]
            N8N_INT[n8n + Auth]
            GF_INT[Grafana + Auth]
        end
    end

    subgraph "User Access"
        VPN[VPN Gateway]
        USERS[Authenticated Users]
    end

    DEV -->|UDP 514| FW1
    FW1 -->|Allowed Sources| LS_DMZ
    LS_DMZ -->|Internal Only| LS_PROC
    LS_PROC --> ES_INT
    ES_INT --> KB_INT
    ES_INT --> GF_INT
    ES_INT --> N8N_INT

    USERS --> VPN
    VPN --> KB_INT
    VPN --> GF_INT
    VPN --> N8N_INT
```

## Deployment Options

### Option 1: Docker Compose (Current)
- **Best for**: Development, testing, small networks
- **Pros**: Simple, fast setup
- **Cons**: Single host, limited scalability

### Option 2: Docker Swarm
- **Best for**: Medium networks, multi-host
- **Pros**: Built-in orchestration, easy scaling
- **Cons**: Less ecosystem support than K8s

### Option 3: Kubernetes
- **Best for**: Large enterprise deployments
- **Pros**: Advanced orchestration, auto-scaling, self-healing
- **Cons**: Complex setup

### Option 4: Managed Services
- **Best for**: Focus on automation, not infrastructure
- **Pros**: Elastic Cloud (ES), n8n Cloud
- **Cons**: Cost, less control

## Monitoring & Observability

```mermaid
graph LR
    subgraph "Metrics Collection"
        PROM[Prometheus]
        PROM --> |Scrape| ES_METRICS[ES Metrics]
        PROM --> |Scrape| LS_METRICS[Logstash Metrics]
        PROM --> |Scrape| DOCKER[Docker Metrics]
    end

    subgraph "Visualization"
        PROM --> GRAF_MON[Grafana<br/>System Monitoring]
    end

    subgraph "Alerting"
        PROM --> ALERT[Alert Manager]
        ALERT --> NOTIFY[Notifications]
    end

    subgraph "Health Checks"
        HC[Health Check Script]
        HC --> CHECK_ES[ES Health]
        HC --> CHECK_LS[Logstash Health]
        HC --> CHECK_KB[Kibana Health]
        HC --> CHECK_N8N[n8n Health]
    end
```

## Future Enhancements

1. **Machine Learning**
   - Anomaly detection for log patterns
   - Predictive alerting
   - Auto-tuning of severity thresholds

2. **Advanced Analytics**
   - Network topology visualization
   - Correlation of events across devices
   - Root cause analysis automation

3. **Integration Expansion**
   - SNMP trap processing
   - NetFlow/sFlow collection
   - API polling for device stats

4. **Multi-tenancy**
   - Separate indices per team/department
   - Role-based access control
   - Custom dashboards per user

## Performance Tuning

### Elasticsearch Optimization
- Use SSD storage
- Increase heap size (50% of RAM, max 32GB)
- Optimize index refresh interval
- Implement ILM for old data

### Logstash Optimization
- Increase pipeline workers
- Use persistent queues
- Batch size tuning
- Filter optimization

### Network Optimization
- Use TCP for reliable delivery
- Implement syslog relay for remote sites
- Compress traffic over WAN
- Use multicast for scalability

## Disaster Recovery

```mermaid
graph LR
    subgraph "Primary Site"
        ES_PRI[(Elasticsearch<br/>Primary)]
        LS_PRI[Logstash<br/>Primary]
    end

    subgraph "DR Site"
        ES_DR[(Elasticsearch<br/>Replica)]
    end

    subgraph "Backup Storage"
        S3[S3/Object Storage<br/>Snapshots]
    end

    LS_PRI --> ES_PRI
    ES_PRI -.->|Cross-Cluster<br/>Replication| ES_DR
    ES_PRI -.->|Snapshots| S3
    ES_DR -.->|Restore| S3
```

## Conclusion

This architecture provides a solid foundation for network log management with:
- **Scalability**: From single host to enterprise cluster
- **Flexibility**: Easily add new device types and workflows
- **Reliability**: Health checks and redundancy options
- **Extensibility**: Plugin architecture for custom processing

The modular design allows you to start small and scale as needed, making it ideal for both learning and production use.
