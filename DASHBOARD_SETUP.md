# Dashboard Setup Guide

Complete instructions for importing and configuring dashboards in both Kibana and Grafana.

## 📊 Kibana Dashboard Setup

### Step 1: Create Index Pattern (Required First!)

Before importing dashboards, you MUST create an index pattern:

1. **Open Kibana**: http://localhost:5601
2. **Click** the hamburger menu (☰) in the top left
3. **Navigate to**: Management → Stack Management
4. **Click**: "Index Patterns" (under Kibana section)
5. **Click**: "Create index pattern" button
6. **Enter**: `network-syslogs-*`
7. **Click**: "Next step"
8. **Select time field**: `@timestamp`
9. **Click**: "Create index pattern"

### Step 2: Import Kibana Dashboard

1. **Go to**: Management → Stack Management
2. **Click**: "Saved Objects" (under Kibana section)
3. **Click**: "Import" button (top right)
4. **Click**: "Import" and select file:
   ```
   /Users/nirajbajpai/n8n/network-lab-automation/kibana/dashboards/network-monitoring-dashboard.ndjson
   ```
5. **Check**: "Automatically overwrite conflicts" (if asked)
6. **Click**: "Import"
7. **Click**: "Done"

### Step 3: View Kibana Dashboard

1. **Click** hamburger menu (☰)
2. **Navigate to**: Analytics → Dashboard
3. **Click**: "Network Monitoring Dashboard"
4. You should see:
   - Events Over Time (line chart)
   - Top Devices by Log Count (horizontal bar chart)

### Kibana Dashboard Features:

- **Events Over Time**: Time series showing log volume
- **Top Devices**: Bar chart of most active devices
- **Interactive**: Click on any visualization to filter
- **Time Range**: Adjust time range in top right
- **Search**: Use KQL query bar to filter logs

---

## 📈 Grafana Dashboard Setup

### Step 1: Configure Elasticsearch Datasource

1. **Login to Grafana**: http://localhost:3000
   - Username: `admin`
   - Password: `netlab2024`

2. **Click** gear icon (⚙️) → **Data sources**

3. **Click**: "Elasticsearch-Network-Logs" (should already exist)

4. **Configure** (if not already set):
   - **Name**: Elasticsearch-Network-Logs
   - **URL**: http://elasticsearch:9200
   - **Index name**: `[network-syslogs-]YYYY.MM.DD` (time-based pattern for Grafana 12.x)
   - **Time field name**: `@timestamp`
   - **Version**: 8.0+
   - **Min time interval**: 10s
   - **Note**: Grafana 12.x requires time-based patterns like `[prefix-]YYYY.MM.DD` instead of wildcards

5. **Scroll down** and click **"Save & test"**
   - Should show: "✓ Index OK. Time field name OK."

### Step 2: Import Grafana Dashboard

**Method 1: Via UI (Recommended)**

1. **Click** the "+" icon or "Dashboards" in left sidebar
2. **Click**: "Import" button (top right)
3. **Click**: "Upload JSON file"
4. **Select file**:
   ```
   /Users/nirajbajpai/n8n/network-lab-automation/grafana/dashboards/network-monitoring.json
   ```
5. **Configure**:
   - Name: Network Monitoring Dashboard (pre-filled)
   - Folder: General (or choose another)
   - UID: network-monitoring (pre-filled)
6. **Select datasource**: Choose "Elasticsearch-Network-Logs"
7. **Click**: "Import"

**Method 2: Copy-Paste JSON**

1. **Click** "+" → "Import"
2. **Open the dashboard file** in a text editor
3. **Copy** the entire JSON content
4. **Paste** into the "Import via panel json" text box
5. **Click**: "Load"
6. **Select datasource** and click "Import"

### Step 3: View Grafana Dashboard

The dashboard should now be visible with these panels:

1. **Total Log Events** - Big number showing total logs
2. **Log Events Over Time** - Time series graph
3. **Unique Devices** - Count of unique network devices
4. **Top 10 Devices by Log Count** - Pie chart
5. **Device Log Summary** - Table view
6. **Top Log Message Types** - Horizontal bar chart
7. **Recent Log Events** - Detailed table of recent logs

### Grafana Dashboard Features:

- **Time Range Picker**: Top right corner
- **Refresh Rate**: Set auto-refresh (e.g., every 5s)
- **Variables**: Can add filters for devices, severity, etc.
- **Panels**: Click and drag to resize
- **Edit**: Click panel title → Edit to customize
- **Share**: Click share icon to create public link

---

## 🎨 Customizing Your Dashboards

### Kibana Customizations

**Add More Visualizations:**

1. **Go to**: Visualize Library
2. **Click**: "Create visualization"
3. **Choose type**: Line, Bar, Pie, Metric, etc.
4. **Select index**: `network-syslogs-*`
5. **Configure**:
   - Metrics: Count, Sum, Average, etc.
   - Buckets: Date Histogram, Terms, Filters, etc.
6. **Save** and add to dashboard

**Example Visualizations to Create:**

- **Severity Pie Chart**:
  - Type: Pie
  - Bucket: Terms on `severity_category.keyword`

- **Interface Status Timeline**:
  - Type: Line
  - Filter: `event_type:interface_status`
  - X-axis: Date Histogram on `@timestamp`
  - Split Series: Terms on `link_status.keyword`

- **Security Events Map** (if you have GeoIP data):
  - Type: Maps
  - Layer: Documents
  - Field: `geoip.location`

### Grafana Customizations

**Edit Panels:**

1. **Click** panel title → "Edit"
2. **Modify query**: Change metrics, grouping, filters
3. **Change visualization**: Click visualization type dropdown
4. **Add transformations**: Filter, rename, calculate
5. **Apply** changes

**Add New Panels:**

1. **Click** "Add panel" button (top right)
2. **Select datasource**: Elasticsearch-Network-Logs
3. **Configure query**:
   ```
   Metrics: Count
   Group by: Terms (select field)
   ```
4. **Choose visualization type**
5. **Save** panel

**Create Variables for Filtering:**

1. **Click** dashboard settings (gear icon)
2. **Variables** → "Add variable"
3. **Type**: Query
4. **Datasource**: Elasticsearch-Network-Logs
5. **Query**: `{"find": "terms", "field": "hostname.keyword"}`
6. **Use in panels**: Filter by `$variable_name`

---

## 🔍 Useful Queries

### Kibana KQL Queries

```
# High severity events only
severity_category: "HIGH"

# Specific device
hostname: "router1.lab.local"

# Interface down events
link_status: "down"

# Security events
event_type: "security_event"

# Combine filters
hostname: router* AND link_status: down

# Time range (relative)
@timestamp >= now-1h

# Multiple devices
hostname: (router1* OR switch*)

# NOT operator
NOT hostname: "router1*"

# Wildcard search in message
syslog_message: *error* OR syslog_message: *fail*
```

### Grafana Elasticsearch Queries

```json
// High severity only
{"query": "severity_category:HIGH"}

// Specific device
{"query": "hostname:router1.lab.local"}

// Interface events
{"query": "event_type:interface_status"}

// Boolean query
{"query": "hostname:router* AND link_status:down"}
```

---

## 📊 Dashboard Panel Ideas

### Additional Panels to Create:

1. **Critical Events Timeline**
   - Filter: HIGH severity
   - Visualization: Time series
   - Alert threshold: > 10 events/min

2. **Device Health Status**
   - Last log from each device
   - Color by time since last seen
   - Table or status map

3. **Top Error Messages**
   - Terms aggregation on `syslog_message.keyword`
   - Filter: severity HIGH
   - Word cloud or bar chart

4. **Protocol Events**
   - Filter: BGP, OSPF, EIGRP
   - Group by protocol type
   - Stacked area chart

5. **Login Activity**
   - Filter: LOGIN, AAA
   - Success vs Failed
   - Pie chart or gauge

6. **Interface Flapping Detection**
   - Count state changes per interface
   - Filter: link_status changes
   - Alert if > 3 changes in 5 minutes

7. **Geographic Source Map** (if using GeoIP)
   - Map visualization
   - Plot source_ip locations
   - Size by event count

---

## 🚨 Setting Up Alerts

### Kibana Alerting

1. **Go to**: Observability → Alerts
2. **Click**: "Create rule"
3. **Define conditions**:
   - Index: network-syslogs-*
   - When: count() > 100
   - Over: last 5 minutes
   - Grouped by: hostname.keyword
4. **Actions**: Email, Slack, Webhook
5. **Save** rule

### Grafana Alerting

1. **Edit panel** with metric you want to alert on
2. **Click**: Alert tab
3. **Create alert rule**:
   - Condition: WHEN count() IS ABOVE 50
   - For: 5 minutes
4. **Notifications**: Add contact point
5. **Save** dashboard

---

## 🔧 Troubleshooting

### Kibana Issues

**No Data in Dashboard:**
- Verify index pattern exists: Management → Index Patterns
- Check time range (top right) - expand to "Last 7 days"
- Verify data exists: `curl http://localhost:9200/network-syslogs-*/_count`

**Import Fails:**
- Ensure index pattern is created FIRST
- Check file path is correct
- Try importing manually via copy-paste

**Visualizations Empty:**
- Adjust time range
- Check field names match your data
- Use Discover to verify fields exist

### Grafana Issues

**No Data in Panels:**
- Check datasource configuration
- Click "Query Inspector" to see actual query
- Verify index name and time field
- Check time range in top right

**Datasource Connection Failed:**
- URL should be: http://elasticsearch:9200
- Not: http://localhost:9200 (won't work from container)
- Test connection: Settings → Data Sources → Save & test

**"Invalid index pattern" Error in Explore:**
- **Symptom**: Error message "failed to get indices from index pattern. invalid index pattern network-syslogs-*"
- **Cause**: Grafana 12.x requires time-based index patterns instead of wildcards
- **Fix**: Change index pattern from `network-syslogs-*` to `[network-syslogs-]YYYY.MM.DD`
- **Where**: Settings → Data Sources → Elasticsearch-Network-Logs → Database field

**Panels Show Error:**
- Check Elasticsearch is running: `docker-compose ps elasticsearch`
- Verify index exists: `curl http://localhost:9200/_cat/indices`
- Check Grafana logs: `docker-compose logs grafana`

---

## 💡 Tips for Better Dashboards

1. **Use Consistent Time Ranges**: Set default time range for all dashboards
2. **Add Descriptions**: Describe what each panel shows
3. **Organize Logically**: Group related panels together
4. **Use Variables**: Make dashboards interactive with filters
5. **Set Refresh Rates**: Auto-refresh for real-time monitoring
6. **Add Annotations**: Mark important events on timelines
7. **Use Thresholds**: Color code metrics (green/yellow/red)
8. **Create Multiple Dashboards**: Overview, Device Detail, Security, etc.
9. **Export Regularly**: Backup your dashboard JSON files
10. **Share with Team**: Use Grafana's sharing features

---

## 📚 Next Steps

1. **Create Index Pattern** in Kibana ✓
2. **Import Dashboards** in both platforms ✓
3. **Customize** visualizations for your needs
4. **Add Alerts** for critical events
5. **Create Additional Dashboards**:
   - Security Dashboard
   - Device Health Dashboard
   - Performance Dashboard
   - Compliance Dashboard
6. **Set Up Auto-Refresh** for real-time monitoring
7. **Configure Alerting** rules
8. **Share Dashboards** with your team

---

## 🎓 Learning Resources

- **Kibana**: https://www.elastic.co/guide/en/kibana/current/dashboard.html
- **Grafana**: https://grafana.com/docs/grafana/latest/dashboards/
- **KQL**: https://www.elastic.co/guide/en/kibana/current/kuery-query.html
- **Elasticsearch DSL**: https://www.elastic.co/guide/en/elasticsearch/reference/current/query-dsl.html

---

**Your dashboards are ready to use!** 🎉

Access them at:
- **Kibana**: http://localhost:5601/app/dashboards
- **Grafana**: http://localhost:3000/dashboards
