# Real-Time SAP Integration with Rule Agent

## Overview
This system enables real-time SAP server connectivity with AI-powered rule analysis through the Rule Agent. It provides multiple ways to consume SAP data and trigger intelligent rule creation.

## Architecture

```
┌─────────────┐
│   SAP       │
│  Server     │
└──────┬──────┘
       │ (HTTP/OData)
       │
┌──────▼────────────────────────────────────────┐
│  SAPClient                                     │
│  - Connection Management                       │
│  - API Calls (get, post)                       │
│  - Error Handling                              │
└──────┬────────────────────────────────────────┘
       │
┌──────▼──────────────────────────────────────────┐
│  RealtimeSAPMonitor                            │
│  - Background Threading                        │
│  - Polling/Heartbeat                           │
│  - Change Detection                            │
│  - Callback Notifications                      │
└──────┬──────────────────────────────────────────┘
       │
┌──────▼─────────────────────────────────────────────┐
│  Django API Endpoints                             │
│  - /sap/realtime/stream/  (SSE Streaming)        │
│  - /sap/realtime/data/    (Current Data)         │
│  - /sap/realtime/start/   (Start Monitoring)     │
│  - /sap/realtime/stop/    (Stop Monitoring)      │
│  - /sap/rule-agent/       (Rule Analysis)        │
└──────┬─────────────────────────────────────────────┘
       │
┌──────▼──────────────────────────────────────────────┐
│  Rule Agent (LangGraph)                            │
│  - Intent Recognition                              │
│  - Field Extraction                                │
│  - Rule Generation                                 │
│  - CDS Code Generation                             │
└──────────────────────────────────────────────────────┘
```

## API Endpoints

### 1. Test SAP Connection
```bash
GET /sap/test-sap/
```
**Response:**
```json
{
  "status": "connected",
  "message": "SAP server is reachable",
  "data": { "badge_count": 5 }
}
```

### 2. Get Real-Time Data
```bash
GET /sap/realtime/data/
```
**Response:**
```json
{
  "status": "success",
  "data": {
    "timestamp": "2026-03-10T10:30:00",
    "status": "connected",
    "badge": { ... },
    "notifications": { ... }
  },
  "connection_status": "connected"
}
```

### 3. Server-Sent Events Stream (Real-time)
```bash
GET /sap/realtime/stream/
```
**Usage (JavaScript):**
```javascript
const eventSource = new EventSource('http://localhost:8001/sap/realtime/stream/');
eventSource.onmessage = function(event) {
  const data = JSON.parse(event.data);
  console.log('SAP Data:', data);
};
```

### 4. Start Real-Time Monitoring
```bash
POST /sap/realtime/start/
Content-Type: application/json

{
  "poll_interval": 5
}
```
**Response:**
```json
{
  "status": "success",
  "message": "Real-time monitoring started",
  "poll_interval": 5
}
```

### 5. Stop Real-Time Monitoring
```bash
POST /sap/realtime/stop/
```
**Response:**
```json
{
  "status": "success",
  "message": "Real-time monitoring stopped"
}
```

### 6. Trigger Rule Agent Analysis
```bash
POST /sap/rule-agent/
Content-Type: application/json

{
  "user_input": "Create a fraud detection rule for transactions over $1000"
}
```
**Response:**
```json
{
  "status": "success",
  "intent": "fraud_detection",
  "collected_fields": { ... },
  "missing_fields": [ ... ],
  "cds_code": "...",
  "approved": false,
  "messages": [ ... ]
}
```

### 7. Generic SAP API
```bash
POST /sap/api/
Content-Type: application/json

{
  "endpoint": "/sap/opu/odata4/iwngw/notification/...",
  "params": { "key": "value" }
}
```

## Usage Examples

### Example 1: Python - Real-time Monitoring
```python
import requests
import json

# Start monitoring
response = requests.post(
    'http://localhost:8001/sap/realtime/start/',
    json={'poll_interval': 5}
)
print(response.json())

# Get current data
response = requests.get('http://localhost:8001/sap/realtime/data/')
data = response.json()
print(f"Status: {data['connection_status']}")
print(f"Notifications: {len(data['data'].get('notifications', []))}")

# Stop monitoring
response = requests.post('http://localhost:8001/sap/realtime/stop/')
print(response.json())
```

### Example 2: JavaScript - Real-time Streaming
```javascript
// Connect to SSE stream
const eventSource = new EventSource('http://localhost:8001/sap/realtime/stream/');

eventSource.onmessage = function(event) {
  const sapData = JSON.parse(event.data);
  console.log('Received SAP Data:', sapData);
  updateDashboard(sapData);
};

eventSource.onerror = function() {
  console.error('Connection lost');
  eventSource.close();
};
```

### Example 3: Trigger Rule Agent with SAP Data
```python
import requests

# Analyze SAP data with Rule Agent
response = requests.post(
    'http://localhost:8001/sap/rule-agent/',
    json={
        "user_input": "Analyze this notification pattern and create fraud rules"
    }
)
analysis = response.json()
print(f"Agent Intent: {analysis['intent']}")
print(f"Generated CDS Code:\n{analysis['cds_code']}")
```

### Example 4: Curl - Test Real-time
```bash
# Test connection
curl http://localhost:8001/sap/test-sap/

# Get real-time data
curl http://localhost:8001/sap/realtime/data/

# Start monitoring
curl -X POST http://localhost:8001/sap/realtime/start/ \
  -H "Content-Type: application/json" \
  -d '{"poll_interval": 5}'

# Stream real-time data
curl http://localhost:8001/sap/realtime/stream/
```

## Running Tests

```bash
cd d:\Gopinath\sap_integration

# Run comprehensive test suite
python test_realtime_integration.py

# Run specific test
python test_rule_agent_api.py
```

## Environment Variables

Configure in `.env`:
```env
SAP_BASE_URL=https://s42023.demo23.com:8117
SAP_USERNAME=s4hana1
SAP_PASSWORD=welcome@34
SAP_VERIFY_SSL=False
```

## Key Features

1. **Real-time Polling**: Background thread continuously polls SAP for updates
2. **Change Detection**: Only triggers callbacks when data changes
3. **SSE Streaming**: Push updates to connected clients in real-time
4. **AI Analysis**: Each update can be analyzed by the Rule Agent
5. **Error Handling**: Graceful degradation and reconnection
6. **Extensible**: Easy to add more endpoints and analysis rules

## Performance Considerations

- **Poll Interval**: Default 5 seconds (configurable)
- **Change Detection**: Minimizes callback overhead
- **Threading**: Non-blocking background monitoring
- **Timeout**: 30-second HTTP timeout for SAP calls
- **Retry Logic**: Automatic reconnection on failure

## Troubleshooting

### Monitor not updating
```python
monitor = get_monitor()
print(f"Running: {monitor.is_running}")
print(f"Last Data: {monitor.get_current_data()}")
print(f"Status: {monitor.get_connection_status()}")
```

### SAP connection error
```bash
curl -v https://s42023.demo23.com:8117/sap/opu/odata4/iwngw/notification/default/iwngw/notification_srv/0001/GetBadgeNumber()
```

### Check Django logs
```bash
# Monitor Django for real-time logs
python manage.py runserver --verbosity=2
```

## Next Steps

1. Deploy to production with proper SSL
2. Add database persistence for analysis history
3. Implement alert rules for anomalies
4. Add user authentication and authorization
5. Create dashboard for real-time visualization
6. Set up automated testing
