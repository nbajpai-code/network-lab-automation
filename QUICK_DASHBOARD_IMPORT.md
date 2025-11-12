# Quick Dashboard Import Guide

## 🚀 Kibana Dashboard (5 Minutes)

### Step 1: Create Index Pattern
```
☰ Menu → Management → Stack Management → Index Patterns → Create
Index pattern: network-syslogs-*
Time field: @timestamp
```

### Step 2: Import Dashboard
```
☰ Menu → Management → Stack Management → Saved Objects → Import
File: kibana/dashboards/network-monitoring-dashboard.ndjson
```

### Step 3: View Dashboard
```
☰ Menu → Analytics → Dashboard → Network Monitoring Dashboard
```

---

## 📊 Grafana Dashboard (3 Minutes)

### Step 1: Login
```
URL: http://localhost:3000
Username: admin
Password: netlab2024
```

### Step 2: Import Dashboard
```
Dashboards → Import → Upload JSON file
File: grafana/dashboards/network-monitoring.json
Datasource: Elasticsearch-Network-Logs
→ Import
```

### Step 3: View Dashboard
```
Dashboards → Network Monitoring Dashboard
```

---

## ✅ Quick Verification

**Check if working:**
```bash
# Verify data exists
curl http://localhost:9200/network-syslogs-*/_count

# Should show: {"count":51,...}
```

**Kibana URL:** http://localhost:5601/app/dashboards
**Grafana URL:** http://localhost:3000/dashboards

---

## 🎯 What You'll See

### Kibana Dashboard:
- Events Over Time (line chart)
- Top 10 Devices (bar chart)

### Grafana Dashboard:
- Total Log Events (stat)
- Log Events Over Time (time series)
- Unique Devices (stat)
- Top 10 Devices (pie chart)
- Device Log Summary (table)
- Top Log Message Types (bar chart)
- Recent Log Events (detailed table)

---

**Full instructions: See DASHBOARD_SETUP.md**
