"""
Real-time SAP data streaming integration with Rule Agent
"""

import json
import logging
from typing import Dict, Optional
from agent.graph import process_rule_request
from sap.services.sap_client import SAPClient
from sap.services.realtime_monitor import get_monitor

logger = logging.getLogger(__name__)


class RealtimeSAPRuleAgent:
    """Integrates real-time SAP data with Rule Agent for live analysis"""

    def __init__(self):
        self.sap_client = SAPClient()
        self.monitor = get_monitor()
        self.analysis_rules = []

    def analyze_sap_data_with_agent(self, sap_data: Dict) -> Dict:
        """
        Analyze SAP real-time data using the Rule Agent
        """
        try:
            # Convert SAP data to natural language for the agent
            analysis_prompt = self._format_sap_data_for_agent(sap_data)
            
            # Process through the agent
            result = process_rule_request(analysis_prompt)
            
            return {
                "status": "success",
                "sap_data": sap_data,
                "agent_analysis": {
                    "intent": result.get("intent"),
                    "collected_fields": result.get("collected_fields"),
                    "missing_fields": result.get("missing_fields"),
                    "cds_code": result.get("cds_code"),
                    "approved": result.get("approved")
                }
            }
        except Exception as e:
            logger.error(f"Analysis error: {str(e)}")
            return {
                "status": "error",
                "message": str(e)
            }

    def _format_sap_data_for_agent(self, sap_data: Dict) -> str:
        """
        Format SAP data into a natural language prompt for the agent
        """
        prompt_parts = []
        
        if sap_data.get("badge"):
            badge = sap_data["badge"]
            prompt_parts.append(f"Badge notification count: {badge}")
        
        if sap_data.get("notifications"):
            notifications = sap_data["notifications"]
            if isinstance(notifications, dict) and "d" in notifications:
                results = notifications["d"].get("results", [])
                if results:
                    prompt_parts.append(f"Found {len(results)} notifications")
                    for notif in results[:3]:  # Show first 3
                        prompt_parts.append(f"- {notif}")
        
        prompt = "Analyze this SAP data and create appropriate fraud detection rules: " + "; ".join(prompt_parts)
        return prompt

    def set_monitoring_callback(self):
        """
        Set up callback for real-time monitoring with agent analysis
        """
        def callback(data: Dict):
            logger.info(f"New SAP data received: {data}")
            if data.get("status") == "connected":
                analysis = self.analyze_sap_data_with_agent(data)
                logger.info(f"Agent analysis: {analysis}")
        
        self.monitor.add_callback(callback)
        if not self.monitor.is_running:
            self.monitor.start()

    def stop_monitoring(self):
        """Stop the monitoring"""
        self.monitor.stop()


# Global instance
_realtime_agent = None


def get_realtime_agent() -> RealtimeSAPRuleAgent:
    """Get or create the global real-time SAP Rule Agent"""
    global _realtime_agent
    if _realtime_agent is None:
        _realtime_agent = RealtimeSAPRuleAgent()
    return _realtime_agent
