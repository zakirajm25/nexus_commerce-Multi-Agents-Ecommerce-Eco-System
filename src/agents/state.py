"""
LangGraph State Definition for Nexus-Commerce
Defines the shared state structure for the agentic workflow
"""

from typing import TypedDict, List, Dict, Optional, Literal
from datetime import datetime


class UserContext(TypedDict):
    """User behavioral context"""
    session_id: str
    user_id: str
    intent_score: float  # 0-100
    archetype: Literal['researcher', 'impulse_buyer', 'at_risk', 'browser', 'new_visitor']
    engagement_metrics: Dict[str, int]
    confidence: Literal['low', 'medium', 'high']


class ProductContext(TypedDict):
    """Product and inventory context"""
    product_id: str
    name: str
    base_price: float
    current_stock: int
    demand_forecast: List[Dict]
    similar_products: List[Dict]


class NegotiationState(TypedDict):
    """Current negotiation state"""
    negotiation_id: str
    initial_price: float
    current_offer: float
    counter_offers: List[Dict]
    discount_percent: float
    agent_reasoning: str
    status: Literal['pending', 'accepted', 'rejected', 'escalated']


class UIUpdate(TypedDict):
    """UI mutation instructions"""
    layout_id: str
    components: List[str]
    data: Dict
    timestamp: str


class CommerceState(TypedDict):
    """
    The complete state for the Nexus-Commerce agentic workflow.
    This state is passed between all LangGraph nodes.
    """
    # User Information
    user_context: Optional[UserContext]
    
    # Product Information
    product_context: Optional[ProductContext]
    
    # Negotiation State
    negotiation: Optional[NegotiationState]
    
    # UI Mutations
    ui_updates: List[UIUpdate]
    
    # Workflow Control
    current_step: str
    selected_strategy: Optional[Literal['discount', 'procurement', 'support', 'upsell']]
    needs_human_approval: bool
    approval_reason: Optional[str]
    
    # Agent Messages
    messages: List[Dict[str, str]]
    
    # Metadata
    workflow_id: str
    started_at: str
    updated_at: str


def create_initial_state(session_id: str, product_id: str) -> CommerceState:
    """Create initial state for a new workflow"""
    now = datetime.now().isoformat()
    
    return CommerceState(
        user_context=None,
        product_context=None,
        negotiation=None,
        ui_updates=[],
        current_step='initialize',
        selected_strategy=None,
        needs_human_approval=False,
        approval_reason=None,
        messages=[],
        workflow_id=f"WF-{datetime.now().strftime('%Y%m%d%H%M%S')}",
        started_at=now,
        updated_at=now
    )


def update_state_timestamp(state: CommerceState) -> CommerceState:
    """Update the state timestamp"""
    state['updated_at'] = datetime.now().isoformat()
    return state
