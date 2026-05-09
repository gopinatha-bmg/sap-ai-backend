# Rule Database & API Setup Complete ✅

## Summary of Changes

You now have a complete rule management system with:
- ✅ Enhanced Django `Rule` model with full lifecycle management
- ✅ `RuleSimulation` model for tracking simulation history
- ✅ 6 new API endpoints for CRUD operations
- ✅ Database migrations applied
- ✅ Real backend API service for frontend

---

## Database Schema

### Rule Model
Stores comprehensive fraud detection rules:
```python
- id (CharField, Primary Key)
- name (CharField)
- description (TextField)
- status (DRAFT | SIMULATION | ACTIVE | DEPLOYED | ARCHIVED)
- lifecycle (Same as status)
- module (FI | CO | MM | SD | HR | PM | PP)
- risk (LOW | MEDIUM | HIGH | CRITICAL)
- version (CharField, default '1.0.0')
- origin (CharField: 'AI Architect', 'System', 'API')
- thresholds (JSONField: {amountThreshold, frequencyLimit, timeWindow, varianceThreshold})
- cds_code (TextField: SAP CDS code)
- created_date (DateTimeField, auto_now_add)
- updated_date (DateTimeField, auto_now)
- created_by (CharField)
- deployed_env (CharField: 'QA' | 'DEV' | 'PROD')
- activated_at (DateTimeField, nullable)
```

### RuleSimulation Model
Tracks simulation history:
```python
- rule (ForeignKey to Rule)
- sim_id (CharField, unique)
- environment (CharField)
- mode (test | live)
- run_at (DateTimeField, auto_now_add)
- transactions_scanned (IntegerField)
- false_positive_rate (FloatField)
- performance (CharField)
- anomalies_detected (IntegerField)
- date_from (DateField, nullable)
- date_to (DateField, nullable)
```

---

## API Endpoints

### 1. List/Create Rules
**GET** `/sap/rules/` - List all rules with filtering
- Query Parameters:
  - `status` - Filter by status (DRAFT, SIMULATION, ACTIVE, DEPLOYED, ARCHIVED)
  - `module` - Filter by SAP module (FI, CO, MM, SD, HR, PM, PP)
  - `risk` - Filter by risk level (LOW, MEDIUM, HIGH, CRITICAL)
  - `search` - Search by name or description
  - `page` - Pagination (default 1)
  - `page_size` - Items per page (default 20)

**POST** `/sap/rules/` - Create new rule
```json
{
  "id": "RULE-001",
  "name": "String",
  "description": "String",
  "status": "DRAFT",
  "module": "FI",
  "risk": "MEDIUM",
  "thresholds": {
    "amountThreshold": 10000,
    "frequencyLimit": 5,
    "timeWindow": 24,
    "varianceThreshold": 0.2
  },
  "cdsCode": "...",
  "origin": "API",
  "createdBy": "System"
}
```

### 2. Get/Update/Delete Single Rule
**GET** `/sap/rules/{rule_id}/` - Get rule with simulation history

**PUT** `/sap/rules/{rule_id}/` - Update rule
```json
{
  "name": "Updated Name",
  "status": "SIMULATION",
  "lifecycle": "SIMULATION",
  "thresholds": {...},
  "deployedEnv": "QA",
  "activatedAt": "2025-01-20T10:30:00.000Z"
}
```

**DELETE** `/sap/rules/{rule_id}/` - Delete rule

### 3. Run Simulation
**POST** `/sap/rules/{rule_id}/simulate/`
```json
{
  "environment": "QA",
  "mode": "test",
  "transactionsScanned": 10000,
  "falsePositiveRate": 1.5,
  "performance": "< 90ms",
  "anomaliesDetected": 30,
  "dateFrom": "2025-01-01",
  "dateTo": "2025-01-31"
}
```

### 4. Activate Rule
**POST** `/sap/rules/{rule_id}/activate/`
- Requires at least one simulation in history
- Sets status to ACTIVE and records activation timestamp

### 5. Deploy Rule
**POST** `/sap/rules/{rule_id}/deploy/`
```json
{
  "environment": "PROD"
}
```

### 6. Get Statistics
**GET** `/sap/rules/statistics/`
- Returns counts by status, module, and risk level

---

## Frontend Integration

### Updated Service File
File: `src/services/ruleBackendAPI.js`

**Import in components:**
```javascript
import { ruleBackendAPI } from '../../services/ruleBackendAPI';

// Fetch all rules
const result = await ruleBackendAPI.fetchRules({
  status: 'DRAFT',
  module: 'FI',
  page: 1,
  pageSize: 20
});

// Create rule
const newRule = await ruleBackendAPI.createRule({
  name: 'My Rule',
  description: 'Description',
  module: 'FI',
  risk: 'HIGH',
  ...
});

// Run simulation
const sim = await ruleBackendAPI.runSimulation(ruleId, {
  environment: 'QA',
  mode: 'test',
  transactionCount: 10000,
});

// Activate
await ruleBackendAPI.activateRule(ruleId);

// Deploy
await ruleBackendAPI.deployRule(ruleId, 'PROD');
```

### Update Redux Slice
In `src/features/rules/rulesSlice.js`, change the import:

**Before:**
```javascript
import { fetchRulesAPI, ... } from './rulesAPI';
```

**After:**
```javascript
import ruleBackendAPI from '../../services/ruleBackendAPI';
```

Then update thunks to use `ruleBackendAPI` instead of `rulesAPI`.

---

## Data Flow

```
Frontend Component (RuleLibraryFull.jsx)
    ↓
Redux Thunk (rulesSlice.js)
    ↓
Rule Backend Service (ruleBackendAPI.js)
    ↓
API Client with Interceptors (apiClient.js)
    ↓
Django API Endpoints (rule_views.py)
    ↓
Database Models (models.py)
    ↓
PostgreSQL/SQLite Database
```

---

## Backward Compatibility

✅ **FraudDetectionRule** is now a proxy model that inherits from **Rule**
- Existing code using `FraudDetectionRule` continues to work
- All foreign keys automatically updated to use `Rule`

### Migration Notes
Migration `0002_rule_alter_alert_rule_alter_ruleexecution_rule_and_more` includes:
- Creation of new `Rule` model
- Creation of new `RuleSimulation` model  
- Update of `Transaction.detected_by_rule` FK to point to `Rule`
- Update of `RuleExecution.rule` FK to point to `Rule`
- Update of `Alert.rule` FK to point to `Rule`
- `FraudDetectionRule` proxy model for backward compatibility

---

## Testing the API

### 1. Test Connection
```bash
curl http://localhost:8000/sap/test-sap/
```

### 2. Create a Rule
```bash
curl -X POST http://localhost:8000/sap/rules/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test Rule",
    "module": "FI",
    "risk": "HIGH",
    "thresholds": {"amountThreshold": 50000},
    "origin": "API"
  }'
```

### 3. List Rules
```bash
curl http://localhost:8000/sap/rules/?status=DRAFT&module=FI
```

### 4. Run Simulation
```bash
curl -X POST http://localhost:8000/sap/rules/RULE-001/simulate/ \
  -H "Content-Type: application/json" \
  -d '{
    "environment": "QA",
    "mode": "test",
    "transactionsScanned": 10000,
    "falsePositiveRate": 1.5
  }'
```

### 5. Activate Rule
```bash
curl -X POST http://localhost:8000/sap/rules/RULE-001/activate/
```

---

## Next Steps

1. **Update Redux Thunks** - Replace mock API calls with real backend service
2. **Update Components** - Ensure frontend components dispatch thunks correctly
3. **Test Integration** - Run frontend and verify data flows from backend
4. **Add Error Handling** - Add proper error messages in frontend
5. **Environment Configuration** - Update `.env` for production URLs

---

## Files Modified/Created

### Backend
- ✅ `Backend/sap/models.py` - Enhanced Rule model, added RuleSimulation
- ✅ `Backend/sap/rule_views.py` - 6 new API endpoints (CRUD)
- ✅ `Backend/sap/urls.py` - Added route mappings for rule endpoints
- ✅ `Backend/sap/migrations/0002_*.py` - Auto-generated migration

### Frontend
- ✅ `src/services/ruleBackendAPI.js` - Real backend API service

---

## Configuration

### Django Settings
No additional settings required - uses existing Django REST framework setup.

### CORS Headers (if needed)
Already configured in `INSTALLED_APPS` and middleware.

### Database
Supports SQLite (default), PostgreSQL, MySQL - migrations work with all.

---

## Troubleshooting

### "Rule not found" Error
- Ensure rule ID format matches what was created
- Check rule exists in database: `python manage.py shell`

### Simulation creates but rule status not updating
- Check `models.py` Rule.save() method is called
- Verify transaction handling in views

### 404 on `/sap/rules/` endpoint
- Ensure URL pattern is correct in `urls.py`
- Check imports in `urls.py` are correct

### Migration conflicts
- Delete `*.pyc` files and `__pycache__` directories
- Retry: `python manage.py migrate sap`

---

## Database Query Examples

```python
# Get all DRAFT rules
Rule.objects.filter(status='DRAFT')

# Get rules in FI module with HIGH risk
Rule.objects.filter(module='FI', risk='HIGH')

# Get rules with simulations
Rule.objects.filter(simulations__isnull=False).distinct()

# Get simulation history for a rule
rule.simulations.all().order_by('-run_at')

# Count rules by status
from django.db.models import Count
Rule.objects.values('status').annotate(count=Count('id'))
```

---

**Status: READY FOR TESTING** ✅
