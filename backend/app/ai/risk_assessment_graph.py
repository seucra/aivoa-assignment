import logging
import json
from typing import TypedDict, Optional, Dict, Any, List
from langgraph.graph import StateGraph, START, END
from app.schemas.assessment import RiskAssessmentSchema
from app.ai.llm_provider import llm_provider

logger = logging.getLogger(__name__)


class RiskState(TypedDict):
    complaint_data: Dict[str, Any]
    assessment: Optional[Dict[str, Any]]
    error: Optional[str]


def analyze_risk(state: RiskState) -> RiskState:
    """Invokes LLM risk assessment graph for complaint."""
    complaint = state.get("complaint_data", {})
    if not complaint:
        return {**state, "error": "Complaint data is empty"}

    system_prompt = (
        "You are an expert pharmaceutical Quality Assurance Risk Assessor Copilot. "
        "Analyze the factual customer complaint data provided and perform a preliminary risk evaluation.\n\n"
        "EVALUATION CRITERIA:\n"
        "1. Risk Classification:\n"
        "   - HIGH: Particulate contamination, chemical out-of-spec (OOS), sterility breach, incorrect labeling/dosage, active API defects.\n"
        "   - MEDIUM: Physical packaging damage, quantity discrepancies, cosmetic container defects, container closure integrity risk.\n"
        "   - LOW: Minor shipping delays, administrative paperwork issues, minor non-product packaging scuffs.\n"
        "2. Risk Factors: List 2-4 concrete technical risk factors.\n"
        "3. Missing Information: Identify missing analytical data (e.g. FTIR analysis, retain sample check, Certificate of Analysis).\n"
        "4. Recommended Actions: Suggest 2-4 immediate QA triage steps.\n"
        "5. Note: This assessment is an AI Copilot advisory and must be reviewed by a human QA manager."
    )

    user_prompt = f"FACTUAL COMPLAINT STATE:\n{json.dumps(complaint, indent=2)}"

    try:
        assessment_model: RiskAssessmentSchema = llm_provider.invoke_structured(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            response_schema=RiskAssessmentSchema
        )
        return {**state, "assessment": assessment_model.model_dump()}
    except Exception as e:
        logger.error(f"Error in risk assessment graph: {e}")
        return {**state, "error": str(e)}


# Build LangGraph risk workflow
risk_workflow = StateGraph(RiskState)
risk_workflow.add_node("analyze_risk", analyze_risk)
risk_workflow.add_edge(START, "analyze_risk")
risk_workflow.add_edge("analyze_risk", END)

risk_app = risk_workflow.compile()


def run_risk_assessment_workflow(complaint_data: Dict[str, Any]) -> Dict[str, Any]:
    """Runner helper for risk assessment graph."""
    initial_state: RiskState = {
        "complaint_data": complaint_data,
        "assessment": None,
        "error": None
    }
    result_state = risk_app.invoke(initial_state)
    return result_state.get("assessment", {})
