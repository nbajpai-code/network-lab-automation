# Network Lab Automation - Troubleshooting Guide

Complete documentation of issues encountered during setup and their solutions.

---

## Table of Contents

1. [Docker Issues](#docker-issues)
2. [Kibana Issues](#kibana-issues)
3. [Grafana Issues](#grafana-issues)
4. [Browser Compatibility Issues](#browser-compatibility-issues)
5. [Dashboard Data Display Issues](#dashboard-data-display-issues)
6. [Index Pattern Issues](#index-pattern-issues)
7. [Timezone and Time Range Issues](#timezone-and-time-range-issues)
8. [Quick Reference](#quick-reference)

---

## Docker Issues

### Issue 1: Docker Desktop Not Running

**Symptom:**
```bash
$ docker-compose up -d
Cannot connect to the Docker daemon at unix:///var/run/docker.sock
```

**Cause:**
Docker Desktop application was not started on macOS.

**Solution:**
1. Open Docker Desktop application
2. Wait for Docker to fully start (whale icon in menu bar should be steady)
3. Verify Docker is running:
   ```bash
   docker ps
   ```
4. Retry docker-compose command

**Prevention:**
- Set Docker Desktop to start on login: Docker Desktop → Preferences → General → Start Docker Desktop when you log in

---

## Kibana Issues

### Issue 2: Kibana Configuration Validation Errors

**Symptom:**
```bash
FATAL Error: [config validation of [logging].quiet]: definition for this key is missing
FATAL Error: [config validation of [server].cors.allowOrigin]: types that failed validation
```

**Cause:**
- Kibana configuration file (`kibana.yml`) contained settings incompatible with the installed Kibana version
- Settings `logging.quiet`, `logging.verbose`, and CORS settings were deprecated or invalid

**Error Logs:**
```
netlab-kibana | FATAL Error: [config validation of [logging].quiet]: definition for this key is missing
netlab-kibana | FATAL Error: [config validation of [server].cors.allowOrigin]: types that failed validation:
```

**Solution:**
Remove incompatible settings from `kibana/kibana.yml`:

**Before:**
```yaml
server.name: netlab-kibana
server.host: "0.0.0.0"
elasticsearch.hosts: [ "http://elasticsearch:9200" ]
monitoring.ui.container.elasticsearch.enabled: true
logging.quiet: false
logging.verbose: false
server.cors.enabled: true
server.cors.allowOrigin: "*"
```

**After:**
```yaml
server.name: netlab-kibana
server.host: "0.0.0.0"
elasticsearch.hosts: [ "http://elasticsearch:9200" ]
monitoring.ui.container.elasticsearch.enabled: true
```

**Commands to Fix:**
```bash
# Edit kibana.yml and remove incompatible settings
vi kibana/kibana.yml

# Restart Kibana
docker-compose restart kibana

# Verify Kibana is running
docker-compose logs kibana
```

**Prevention:**
- Always check Kibana version compatibility with configuration settings
- Use minimal configuration and add settings incrementally
- Refer to official Kibana documentation for your version

---

## Grafana Issues

### Issue 3: Grafana Plugin Installation Failure

**Symptom:**
```bash
netlab-grafana | ✗ failed to install plugin grafana-elasticsearch-datasource@: 404: Plugin not found
netlab-grafana | Exited with code 1
```

**Cause:**
- Docker Compose environment variable `GF_INSTALL_PLUGINS=grafana-elasticsearch-datasource` tried to install plugin
- The Elasticsearch datasource plugin is built-in to Grafana (not available in plugin registry)

**Solution:**
Remove the plugin installation environment variable from `docker-compose.yml`:

**Before:**
```yaml
grafana:
  image: grafana/grafana:latest
  environment:
    - GF_SECURITY_ADMIN_PASSWORD=netlab2024
    - GF_SECURITY_ADMIN_USER=admin
    - GF_INSTALL_PLUGINS=grafana-elasticsearch-datasource
```

**After:**
```yaml
grafana:
  image: grafana/grafana:latest
  environment:
    - GF_SECURITY_ADMIN_PASSWORD=netlab2024
    - GF_SECURITY_ADMIN_USER=admin
```

**Commands to Fix:**
```bash
# Edit docker-compose.yml and remove GF_INSTALL_PLUGINS line
vi docker-compose.yml

# Recreate Grafana container
docker-compose up -d --force-recreate grafana

# Verify Grafana is running
docker-compose ps grafana
```

**Note:**
The Elasticsearch datasource is built into Grafana and doesn't need separate installation.

---

## Browser Compatibility Issues

### Issue 4: Safari HTTPS Enforcement

**Symptom:**
- User reported: "safari says its using https only"
- Cannot access http://localhost:5601 (Kibana) or http://localhost:3000 (Grafana)
- Safari automatically redirects HTTP to HTTPS

**Cause:**
Safari browser (especially newer versions) automatically upgrades HTTP connections to HTTPS for security, even for localhost.

**Solution:**
Use Chrome or Firefox instead of Safari for accessing local development services:

```bash
# Open in Chrome
open -a "Google Chrome" http://localhost:5601
open -a "Google Chrome" http://localhost:3000

# Or open in Firefox
open -a "Firefox" http://localhost:5601
```

**Alternative Solutions:**
1. Disable HTTPS-only mode in Safari:
   - Safari → Settings → Advanced → Show features for web developers
   - Develop → Disable Local File Restrictions

2. Use actual IP instead of localhost:
   ```
   http://127.0.0.1:5601
   http://127.0.0.1:3000
   ```

3. Configure SSL certificates (more complex, not recommended for local dev)

**Recommendation:**
Use Chrome for development work with Docker containers on localhost.

---

## Dashboard Data Display Issues

### Issue 5: Grafana Dashboard Datasource UID Mismatch

**Symptom:**
- Dashboard imported successfully but shows no data
- No error messages visible in UI
- Panels remain empty despite data existing in Elasticsearch

**Cause:**
Dashboard JSON file contained placeholder datasource UID instead of actual UID from running Grafana instance.

**Dashboard had:**
```json
"datasource": {
  "type": "elasticsearch",
  "uid": "elasticsearch-network"  // Placeholder UID
}
```

**Actual datasource UID:**
```
P327B55D0EB127B3F
```

**Diagnosis:**
```bash
# Get actual datasource UID
curl -u admin:netlab2024 http://localhost:3000/api/datasources | jq '.[] | {name, uid}'

# Output:
{
  "name": "Elasticsearch-Network-Logs",
  "uid": "P327B55D0EB127B3F"
}
```

**Solution:**
Update all datasource references in dashboard JSON:

```bash
# Replace placeholder UID with actual UID
sed -i '' 's/"uid": "elasticsearch-network"/"uid": "P327B55D0EB127B3F"/g' \
  grafana/dashboards/network-monitoring.json

# Re-import dashboard
python3 -c "
import json
with open('grafana/dashboards/network-monitoring.json', 'r') as f:
    dashboard = json.load(f)
wrapper = {'dashboard': dashboard, 'overwrite': True}
with open('/tmp/dashboard-import.json', 'w') as f:
    json.dump(wrapper, f)
"

curl -X POST -H "Content-Type: application/json" -u admin:netlab2024 \
  http://localhost:3000/api/dashboards/db \
  -d @/tmp/dashboard-import.json
```

**Prevention:**
- Always use actual datasource UIDs from running Grafana instance
- Test dashboards after import to verify data display
- Export dashboards with datasource references for portability

---

### Issue 6: Empty Bucket Aggregations Causing Query Errors

**Symptom:**
Grafana logs show errors:
```
level=error msg="Failed to process query to multisearch request builder"
error="received invalid query. invalid query, missing metrics and aggregations"
```

**Cause:**
Dashboard panel queries had empty `bucketAggs` arrays, which Elasticsearch datasource requires for aggregation queries.

**Bad Configuration:**
```json
{
  "query": "*",
  "bucketAggs": [],  // Empty!
  "metrics": [
    {
      "id": "1",
      "type": "count"
    }
  ]
}
```

**Solution:**
Add proper bucket aggregations to all panels:

```json
{
  "query": "*",
  "bucketAggs": [
    {
      "id": "2",
      "type": "date_histogram",
      "field": "@timestamp",
      "settings": {
        "interval": "auto"
      }
    }
  ],
  "metrics": [
    {
      "id": "1",
      "type": "count"
    }
  ]
}
```

**Fixed in Dashboard:**
- Added `date_histogram` bucket aggregation on `@timestamp` field
- Set interval to "auto" for automatic time bucketing
- Applied to all panels requiring aggregations

---

## Index Pattern Issues

### Issue 7: Invalid Index Pattern for Grafana 12.x (CRITICAL)

**Symptom:**
Error in Grafana Explore:
```
failed to get indices from index pattern.
invalid index pattern network-syslogs-*.
Specify an index with a time pattern or select 'No pattern'
```

Dashboard panels show "No data" despite data existing in Elasticsearch.

**Root Cause:**
**Grafana 12.x changed the index pattern format requirement for Elasticsearch datasources.**

- **Old format (Grafana 11.x and earlier):** `network-syslogs-*` (wildcard pattern)
- **New format (Grafana 12.x):** `[network-syslogs-]YYYY.MM.DD` (time-based pattern)

**Diagnosis:**
```bash
# Verify Grafana version
curl http://localhost:3000/api/health | jq '.version'
# Output: "12.2.0"

# Verify data exists
curl http://localhost:9200/network-syslogs-*/_count
# Output: {"count":50,...}

# Check datasource configuration
curl -u admin:netlab2024 http://localhost:3000/api/datasources/uid/P327B55D0EB127B3F | jq '.database'
# Output: "network-syslogs-*"  <-- This is the problem!

# Check Grafana logs
docker-compose logs grafana | grep -i "error\|invalid"
# Shows: "invalid index pattern network-syslogs-*"
```

**Solution Steps:**

**Step 1: Update Datasource Configuration File**

Edit `grafana/datasources/elasticsearch.yml`:

```yaml
# BEFORE (incorrect for Grafana 12.x)
datasources:
  - name: Elasticsearch-Network-Logs
    type: elasticsearch
    database: "network-syslogs-*"

# AFTER (correct for Grafana 12.x)
datasources:
  - name: Elasticsearch-Network-Logs
    type: elasticsearch
    database: "[network-syslogs-]YYYY.MM.DD"
    jsonData:
      interval: Daily  # Important: matches YYYY.MM.DD pattern
```

**Step 2: Update Running Datasource via API**

```bash
# Create update JSON
cat > /tmp/datasource-update.json << 'EOF'
{
  "uid": "P327B55D0EB127B3F",
  "name": "Elasticsearch-Network-Logs",
  "type": "elasticsearch",
  "access": "proxy",
  "url": "http://elasticsearch:9200",
  "database": "[network-syslogs-]YYYY.MM.DD",
  "jsonData": {
    "esVersion": "8.11.0",
    "timeField": "@timestamp",
    "interval": "Daily",
    "timeInterval": "10s"
  }
}
EOF

# Apply update
curl -X PUT -H "Content-Type: application/json" \
  -u admin:netlab2024 \
  http://localhost:3000/api/datasources/uid/P327B55D0EB127B3F \
  -d @/tmp/datasource-update.json
```

**Step 3: Verify Fix**

```bash
# Check datasource config
curl -u admin:netlab2024 http://localhost:3000/api/datasources/uid/P327B55D0EB127B3F | jq '.database'
# Should show: "[network-syslogs-]YYYY.MM.DD"

# Check Grafana logs - should see no more errors
docker-compose logs grafana --tail 20 | grep error
# Should be clean or only show old errors

# Test in UI: Refresh Explore and Dashboard pages
```

**Index Pattern Syntax Explained:**

| Pattern Type | Syntax | Example Index | When to Use |
|-------------|--------|---------------|-------------|
| Wildcard (Old) | `prefix-*` | `network-syslogs-2025.10.12` | Grafana 11.x and earlier |
| Daily (New) | `[prefix-]YYYY.MM.DD` | `network-syslogs-2025.10.12` | Grafana 12.x, daily indices |
| Monthly | `[prefix-]YYYY.MM` | `logs-2025.10` | Monthly indices |
| Yearly | `[prefix-]YYYY` | `logs-2025` | Yearly indices |
| No pattern | Index name | `single-index` | Single index, no time series |

**Why This Change?**
- Grafana 12.x requires explicit time patterns for better query optimization
- Improves performance by knowing exactly which indices to query
- Prevents accidental queries across too many indices

**Impact:**
- **All existing dashboards** with wildcard patterns will break after upgrading to Grafana 12.x
- **All datasource configurations** must be updated
- This is a **breaking change** that requires manual intervention

---

## Timezone and Time Range Issues

### Issue 8: Data Timestamps in Future (UTC vs Local Time)

**Symptom:**
- Data exists in Elasticsearch but doesn't show in Grafana dashboard
- User in EST/EDT timezone (UTC-4 or UTC-5)
- Logs have UTC timestamps that appear to be "tomorrow"

**Diagnosis:**
```bash
# Check actual data timestamps
curl "http://localhost:9200/network-syslogs-*/_search?size=1" | jq '.hits.hits[0]._source."@timestamp"'
# Output: "2025-10-13T03:21:45.992662101Z"

# User's local time
date
# Output: Sun Oct 12 23:21:45 EDT 2025

# Time difference: 4 hours ahead in UTC
```

**Cause:**
- Logstash adds `@timestamp` field in UTC when processing logs
- User's browser timezone is EDT (UTC-4)
- Default dashboard time range "Last 24 hours" doesn't include future UTC times

**Solutions:**

**Option 1: Expand Time Range (Recommended)**
```json
{
  "time": {
    "from": "now-7d",
    "to": "now+1d"  // Include tomorrow to catch UTC timestamps
  }
}
```

**Option 2: Use Absolute Time Range**
```json
{
  "time": {
    "from": "2025-10-12T00:00:00.000Z",
    "to": "2025-10-14T23:59:59.999Z"
  }
}
```

**Option 3: Configure Grafana Timezone**
- Dashboard Settings → Time options → Timezone → UTC

**Option 4: Regenerate Test Data with Current Timestamps**
```bash
# Delete old indices
curl -X DELETE "http://localhost:9200/network-syslogs-2025.10.13"

# Send new test logs (will use current timestamp)
cd tests/scripts && bash send-test-logs.sh
```

**Prevention:**
- Always use time range that includes slight future buffer (e.g., `now+1d`)
- Be aware of timezone differences when troubleshooting time-based issues
- Consider using UTC timezone in Grafana for consistency

---

## Quick Reference

### Common Diagnostic Commands

```bash
# Check all services running
docker-compose ps

# Check specific service logs
docker-compose logs kibana
docker-compose logs grafana
docker-compose logs elasticsearch
docker-compose logs logstash

# Check Elasticsearch data
curl http://localhost:9200/_cat/indices
curl http://localhost:9200/network-syslogs-*/_count
curl http://localhost:9200/network-syslogs-*/_search?size=1

# Check Grafana datasource
curl -u admin:netlab2024 http://localhost:3000/api/datasources

# Check Grafana version
curl http://localhost:3000/api/health

# Verify services accessible
curl http://localhost:9200      # Elasticsearch
curl http://localhost:5601      # Kibana
curl http://localhost:3000      # Grafana
curl http://localhost:5678      # n8n
```

### Service Restart Commands

```bash
# Restart all services
docker-compose restart

# Restart specific service
docker-compose restart grafana
docker-compose restart kibana
docker-compose restart logstash

# Recreate service (when config changed)
docker-compose up -d --force-recreate grafana

# Stop and remove all containers, then restart
docker-compose down
docker-compose up -d
```

### Log Analysis Commands

```bash
# View last 50 lines
docker-compose logs --tail 50 grafana

# Follow logs in real-time
docker-compose logs -f grafana

# Search for errors
docker-compose logs grafana | grep -i error

# Search for specific pattern
docker-compose logs grafana | grep -i "elasticsearch\|datasource"

# Show timestamps
docker-compose logs -t grafana
```

### Dashboard Troubleshooting Checklist

When dashboard shows no data:

1. **Verify data exists:**
   ```bash
   curl http://localhost:9200/network-syslogs-*/_count
   ```

2. **Check datasource configuration:**
   ```bash
   curl -u admin:netlab2024 http://localhost:3000/api/datasources/uid/P327B55D0EB127B3F
   ```

3. **Verify index pattern (Grafana 12.x):**
   - Should be: `[network-syslogs-]YYYY.MM.DD`
   - NOT: `network-syslogs-*`

4. **Check time range:**
   - Should include data timestamps
   - Try expanding to "Last 7 days"

5. **Check Grafana logs:**
   ```bash
   docker-compose logs grafana --tail 50 | grep error
   ```

6. **Test in Explore:**
   - http://localhost:3000/explore
   - Verify datasource works before troubleshooting dashboard

7. **Check dashboard JSON:**
   - Verify datasource UID matches
   - Ensure bucket aggregations exist
   - Confirm query syntax

---

## Issue Resolution Timeline

Summary of issues in order encountered:

1. ✅ **Docker not running** → Started Docker Desktop
2. ✅ **Kibana config errors** → Removed incompatible settings from kibana.yml
3. ✅ **Grafana plugin failure** → Removed GF_INSTALL_PLUGINS (built-in plugin)
4. ✅ **Safari HTTPS redirect** → Switched to Chrome browser
5. ✅ **Dashboard datasource UID** → Updated JSON with correct UID
6. ✅ **Empty bucket aggregations** → Added date_histogram to queries
7. ✅ **Timezone/time range** → Extended time range to "now+1d"
8. ✅ **Invalid index pattern (MAIN ISSUE)** → Changed to `[network-syslogs-]YYYY.MM.DD`

**Total Issues:** 8
**Total Time to Resolve:** ~2-3 hours
**Root Cause:** Grafana 12.x breaking change in index pattern format

---

## Lessons Learned

1. **Always check software versions** - Grafana 12.x introduced breaking changes
2. **Read error messages carefully** - "invalid index pattern" was the key clue
3. **Browser matters** - Safari's security features can interfere with localhost development
4. **Timezone awareness** - UTC vs local time can cause confusion with time ranges
5. **Test after each change** - Incremental changes make debugging easier
6. **Documentation is crucial** - This troubleshooting guide will help future users

---

## Additional Resources

- [Grafana 12.x Release Notes](https://grafana.com/docs/grafana/latest/whatsnew/)
- [Elasticsearch Datasource Documentation](https://grafana.com/docs/grafana/latest/datasources/elasticsearch/)
- [Kibana Configuration Reference](https://www.elastic.co/guide/en/kibana/current/settings.html)
- [Docker Compose Troubleshooting](https://docs.docker.com/compose/troubleshooting/)

---

**Last Updated:** October 12, 2025
**System Tested:** macOS with Docker Desktop, Grafana 12.2.0, Kibana 8.11.0
**Status:** All issues resolved, system operational
