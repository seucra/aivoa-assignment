import logging
from typing import TypedDict, Optional, Dict, Any
from langgraph.graph import StateGraph, START, END
from app.schemas.complaint import ComplaintExtractionSchema
from app.ai.llm_provider import llm_provider

logger = logging.getLogger(__name__)


class ExtractionState(TypedDict):
    raw_text: str
    cleaned_text: Optional[str]
    extracted_data: Optional[Dict[str, Any]]
    error: Optional[str]


def prepare_input(state: ExtractionState) -> ExtractionState:
    """Preprocesses raw complaint input text."""
    raw_text = state.get("raw_text", "").strip()
    if not raw_text:
        return {**state, "error": "Raw text is empty", "cleaned_text": ""}
    
    cleaned = raw_text.replace("\r\n", "\n")
    return {**state, "cleaned_text": cleaned, "error": None}


def extract_fields(state: ExtractionState) -> ExtractionState:
    """Invokes LLM extraction with ComplaintExtractionSchema."""
    cleaned = state.get("cleaned_text", "")
    if not cleaned or state.get("error"):
        return state

    system_prompt = (
        "You are an expert pharmaceutical Quality Assurance complaint intake assistant. "
        "Your task is to analyze the customer complaint text and extract structured fields. "
        "Rules:\n"
        "1. Extract ONLY explicitly supplied information.\n"
        "2. If a field is not present in the input, return null/None for that field. DO NOT invent or hallucinate facts.\n"
        "3. Preserve batch numbers, product names, and customer names exactly as written.\n"
        "4. Distinguish between total quantity received/ordered and affected quantity.\n"
        "5. Identify product_type if mentioned or strongly implied (API, Finished Dosage Form (FDF), Excipient, etc.)."
    )

    try:
        extraction_model: ComplaintExtractionSchema = llm_provider.invoke_structured(
            system_prompt=system_prompt,
            user_prompt=cleaned,
            response_schema=ComplaintExtractionSchema
        )
        extracted_dict = extraction_model.model_dump(exclude_none=True)
        return {**state, "extracted_data": extracted_dict}
    except Exception as e:
        logger.error(f"Extraction graph error: {e}")
        return {**state, "error": str(e), "extracted_data": {}}


def validate_extraction(state: ExtractionState) -> ExtractionState:
    """Post-processing validation and normalization of extracted fields."""
    extracted = state.get("extracted_data") or {}
    
    # Ensure exact string cleanup on batch numbers and customer names
    if "batch_number" in extracted and isinstance(extracted["batch_number"], str):
        extracted["batch_number"] = extracted["batch_number"].strip()
    
    if "customer_name" in extracted and isinstance(extracted["customer_name"], str):
        extracted["customer_name"] = extracted["customer_name"].strip()

    return {**state, "extracted_data": extracted}


# Build LangGraph workflow
workflow = StateGraph(ExtractionState)
workflow.add_node("prepare_input", prepare_input)
workflow.add_node("extract_fields", extract_fields)
workflow.add_node("validate_extraction", validate_extraction)

workflow.add_edge(START, "prepare_input")
workflow.add_edge("prepare_input", "extract_fields")
workflow.add_edge("extract_fields", "validate_extraction")
workflow.add_edge("validate_extraction", END)

extraction_app = workflow.compile()


def run_extraction_workflow(raw_text: str) -> Dict[str, Any]:
    """Runner helper function for complaint text extraction graph."""
    initial_state: ExtractionState = {
        "raw_text": raw_text,
        "cleaned_text": None,
        "extracted_data": None,
        "error": None
    }
    result_state = extraction_app.invoke(initial_state)
    return result_state.get("extracted_data", {})
