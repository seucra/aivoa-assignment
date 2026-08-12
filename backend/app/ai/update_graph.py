import logging
import json
from typing import TypedDict, Optional, Dict, Any
from langgraph.graph import StateGraph, START, END
from app.schemas.patch import ComplaintPatchSchema
from app.ai.llm_provider import llm_provider

logger = logging.getLogger(__name__)

# Whitelist of editable factual complaint fields
ALLOWED_PATCH_FIELDS = {
    "customer_name",
    "customer_contact",
    "product_name",
    "product_type",
    "batch_number",
    "manufacturing_date",
    "complaint_received_date",
    "quantity",
    "affected_quantity",
    "complaint_description",
    "complaint_category",
    "status"
}


class UpdateState(TypedDict):
    existing_complaint: Dict[str, Any]
    user_instruction: str
    patch_data: Optional[Dict[str, Any]]
    is_ambiguous: bool
    clarification_prompt: Optional[str]
    error: Optional[str]


def interpret_update(state: UpdateState) -> UpdateState:
    """Interprets user update instruction and generates candidate field patch."""
    user_instruction = state.get("user_instruction", "").strip()
    existing_complaint = state.get("existing_complaint", {})

    if not user_instruction:
        return {
            **state,
            "patch_data": {},
            "is_ambiguous": True,
            "clarification_prompt": "Please provide an instruction specifying what field you wish to update."
        }

    # Check for obvious ambiguous instructions
    lower_inst = user_instruction.lower().strip()
    ambiguous_phrases = ["change the complaint", "update it", "fix complaint", "change complaint", "modify it"]
    if lower_inst in ambiguous_phrases or lower_inst == "change":
        return {
            **state,
            "patch_data": {},
            "is_ambiguous": True,
            "clarification_prompt": "Your request is ambiguous. Please specify which field you want to change (e.g., 'Change quantity to 3000 kg')."
        }

    system_prompt = (
        "You are a strict, precise pharmaceutical QMS database update engine. "
        "Your task is to interpret a user's natural language update instruction and produce a JSON patch.\n\n"
        "CRITICAL PARTIAL-UPDATE RULES:\n"
        "1. Set ONLY the field(s) that the user EXPLICITLY requested to modify in their instruction.\n"
        "2. ALL OTHER FIELDS MUST BE NULL / NONE. DO NOT copy existing values from the current complaint state into the patch.\n"
        "3. DO NOT mutate or regenerate customer, product, batch, or description unless the user explicitly named them in their instruction.\n"
        "4. Example: If existing complaint has customer='ABC Pharma', quantity='5000 kg', and user says 'Change quantity to 3000 kg', "
        "your patch MUST contain quantity='3000 kg' and customer_name=null (NOT 'ABC Pharma').\n"
        "5. Preserve exact batch numbers, dates, and measurement units requested."
    )

    user_prompt = (
        f"CURRENT COMPLAINT STATE:\n{json.dumps(existing_complaint, indent=2)}\n\n"
        f"USER INSTRUCTION:\n\"{user_instruction}\""
    )

    try:
        patch_model: ComplaintPatchSchema = llm_provider.invoke_structured(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            response_schema=ComplaintPatchSchema
        )
        
        # Exclude unset/None values strictly!
        raw_patch = patch_model.model_dump(exclude_unset=True, exclude_none=True)
        return {**state, "patch_data": raw_patch, "is_ambiguous": False, "clarification_prompt": None}

    except Exception as e:
        logger.error(f"Error in update graph interpretation: {e}")
        return {**state, "error": str(e), "patch_data": {}, "is_ambiguous": False}


def validate_patch(state: UpdateState) -> UpdateState:
    """Validates the generated patch against whitelist and safety rules."""
    if state.get("is_ambiguous") or state.get("error"):
        return state

    raw_patch = state.get("patch_data") or {}
    validated_patch: Dict[str, Any] = {}

    for key, value in raw_patch.items():
        if key in ALLOWED_PATCH_FIELDS and value is not None:
            # Strip trailing/leading spaces from strings
            if isinstance(value, str):
                value = value.strip()
            validated_patch[key] = value

    if not validated_patch:
        return {
            **state,
            "patch_data": {},
            "is_ambiguous": True,
            "clarification_prompt": "Could not identify any valid field to change from your instruction. Example: 'Change the batch number to PCM-2026-082'."
        }

    return {**state, "patch_data": validated_patch}


# Build LangGraph update workflow
update_workflow = StateGraph(UpdateState)
update_workflow.add_node("interpret_update", interpret_update)
update_workflow.add_node("validate_patch", validate_patch)

update_workflow.add_edge(START, "interpret_update")
update_workflow.add_edge("interpret_update", "validate_patch")
update_workflow.add_edge("validate_patch", END)

update_app = update_workflow.compile()


def run_update_workflow(existing_complaint: Dict[str, Any], user_instruction: str) -> Dict[str, Any]:
    """Runner helper for update graph."""
    initial_state: UpdateState = {
        "existing_complaint": existing_complaint,
        "user_instruction": user_instruction,
        "patch_data": None,
        "is_ambiguous": False,
        "clarification_prompt": None,
        "error": None
    }
    result_state = update_app.invoke(initial_state)
    return {
        "applied_patch": result_state.get("patch_data", {}),
        "is_ambiguous": result_state.get("is_ambiguous", False),
        "clarification_prompt": result_state.get("clarification_prompt"),
        "error": result_state.get("error")
    }
