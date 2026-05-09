"""
Complete Fraud Detection Flow - From Rule Generation to SAP Execution
This demonstrates the end-to-end process of:
1. Generate fraud rule using AI Agent
2. Apply rule to SAP
3. Execute rule on SAP data
4. Get suspicious transactions
"""

import requests
import json
import time

BASE_URL = "http://localhost:8001"

print("=" * 80)
print("COMPLETE FRAUD DETECTION WORKFLOW")
print("=" * 80)

# ============================================================================
# OPTION 1: Step-by-Step Manual Flow
# ============================================================================
print("\n[OPTION 1] STEP-BY-STEP FLOW\n")

# Step 1: Generate Rule
print("[1/4] GENERATING FRAUD DETECTION RULE...")
print("-" * 80)

rule_input = {
    "user_input": "Create a fraud detection rule that flags transactions over $5000 from new locations within 48 hours"
}

response = requests.post(f"{BASE_URL}/sap/rule-agent/", json=rule_input, timeout=30)
print(f"Status: {response.status_code}")

if response.status_code == 200:
    rule_response = response.json()
    print(f"Intent: {rule_response.get('intent')}")
    print(f"Approved: {rule_response.get('approved')}")
    print(f"CDS Code Length: {len(rule_response.get('cds_code', ''))}")
    cds_code = rule_response.get('cds_code')
    print(f"CDS Preview: {cds_code[:150]}...\n" if cds_code else "No CDS code generated\n")
else:
    print(f"Error: {response.json()}\n")
    cds_code = None

# Step 2: Apply Rule to SAP
if cds_code:
    print("[2/4] APPLYING RULE TO SAP...")
    print("-" * 80)
    
    apply_payload = {
        "cds_code": cds_code,
        "rule_name": "HighValueLocationFraudRule"
    }
    
    response = requests.post(
        f"{BASE_URL}/sap/rule-agent/apply/",
        json=apply_payload,
        timeout=30
    )
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        apply_response = response.json()
        rule_id = apply_response.get('rule_id', 'RULE_001')
        print(f"Rule Applied Successfully!")
        print(f"Rule ID: {rule_id}")
        print(f"SAP Response: {json.dumps(apply_response.get('sap_response', {}), indent=2)[:200]}...\n")
    else:
        print(f"Error: {response.json()}\n")
        rule_id = "RULE_001"

    # Step 3: Execute Rule on SAP Data
    print("[3/4] EXECUTING RULE ON SAP DATA...")
    print("-" * 80)
    
    execute_payload = {
        "rule_id": rule_id,
        "entity_type": "Transactions",
        "filters": {"$top": "50"}
    }
    
    response = requests.post(
        f"{BASE_URL}/sap/rule-agent/execute/",
        json=execute_payload,
        timeout=30
    )
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        execute_response = response.json()
        transactions = execute_response.get('suspicious_transactions', [])
        print(f"Suspicious Transactions Found: {execute_response.get('transaction_count', 0)}")
        if transactions:
            print(f"Sample Transactions:")
            for txn in transactions[:3]:
                print(f"  - ID: {txn.get('TransactionID')}, Amount: {txn.get('Amount')}, Customer: {txn.get('CustomerID')}")
        print()
    else:
        print(f"Error: {response.json()}\n")

    # Step 4: Summary
    print("[4/4] EXECUTION COMPLETE")
    print("-" * 80)
    print(f"✓ Rule generated from AI Agent")
    print(f"✓ Rule applied to SAP system")
    print(f"✓ Rule executed on SAP data")
    print(f"✓ Results retrieved\n")

# ============================================================================
# OPTION 2: Complete End-to-End Flow (All-in-One)
# ============================================================================
print("\n[OPTION 2] COMPLETE END-TO-END FLOW (All-in-One)\n")
print("=" * 80)

print("EXECUTING COMPLETE FRAUD DETECTION WORKFLOW...")
print("-" * 80)

complete_payload = {
    "user_input": "Create fraud rule: Flag transactions > $3000 OR multiple failed attempts in 1 hour OR international purchases from 'high-risk' countries"
}

response = requests.post(
    f"{BASE_URL}/sap/rule-agent/complete-flow/",
    json=complete_payload,
    timeout=60
)

print(f"Status: {response.status_code}")

if response.status_code == 200:
    complete_response = response.json()
    print(f"Message: {complete_response.get('message')}\n")
    
    workflow = complete_response.get('workflow', {})
    
    print("STEP 1 - RULE GENERATION:")
    print("-" * 40)
    rule_gen = workflow.get('step_1_rule_generation', {})
    print(f"  Intent: {rule_gen.get('intent')}")
    print(f"  Approved: {rule_gen.get('approved')}")
    print(f"  CDS Code Generated: Yes" if rule_gen.get('generated_cds_code') else "  CDS Code Generated: No")
    
    print("\nSTEP 2 - APPLY TO SAP:")
    print("-" * 40)
    apply_step = workflow.get('step_2_apply_to_sap', {})
    print(f"  Rule ID: {apply_step.get('rule_id')}")
    print(f"  Rule Name: {apply_step.get('rule_name')}")
    print(f"  Status: ACTIVE")
    
    print("\nSTEP 3 - EXECUTE ON DATA:")
    print("-" * 40)
    execute_step = workflow.get('step_3_execute_on_data', {})
    print(f"  Transactions Found: {execute_step.get('transactions_found')}")
    if execute_step.get('transactions'):
        print(f"  Sample Results:")
        for txn in execute_step.get('transactions', [])[:3]:
            print(f"    - {txn}")
    
    print("\nSTEP 4 - SUMMARY:")
    print("-" * 40)
    summary = workflow.get('step_4_summary', {})
    print(f"  Total Suspicious Transactions: {summary.get('total_suspicious')}")
    print(f"  Rule Status: {summary.get('rule_status')}")
    
else:
    error = response.json()
    print(f"Error: {error.get('message')}")

print("\n" + "=" * 80)
print("WORKFLOW COMPLETE")
print("=" * 80)

# ============================================================================
# QUICK REFERENCE
# ============================================================================
print("\nQUICK REFERENCE - API ENDPOINTS:\n")
print("1. Generate Rule:")
print("   POST /sap/rule-agent/")
print("   Payload: {\"user_input\": \"...description...\"}\n")

print("2. Apply Rule to SAP:")
print("   POST /sap/rule-agent/apply/")
print("   Payload: {\"cds_code\": \"...\", \"rule_name\": \"...\"}\n")

print("3. Execute Rule on Data:")
print("   POST /sap/rule-agent/execute/")
print("   Payload: {\"rule_id\": \"...\", \"entity_type\": \"Transactions\"}\n")

print("4. Complete Flow (All-in-One):")
print("   POST /sap/rule-agent/complete-flow/")
print("   Payload: {\"user_input\": \"...description...\"}\n")
