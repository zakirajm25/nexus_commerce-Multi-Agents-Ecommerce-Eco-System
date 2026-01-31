"""
LangGraph State Machine for Nexus-Commerce
Orchestrates the high-level workflow and agent coordination.
Thi is the "Brain" of the autonomous agent.
"""

import json
from typing import Dict, Any
from datetime import datetime

# LangGraph Imports
# StateGraph: The main container for our workflow logic
# END: Special node that signifies the workflow is finished
from langgraph.graph import StateGraph, END
from langchain_community.llms import Ollama
import requests

from .state import CommerceState, UserContext, ProductContext, NegotiationState, UIUpdate, update_state_timestamp


class NexusGraph:
    """
    The strategic orchestrator for Nexus-Commerce.
    Uses LangGraph to manage the high-level workflow.
    
    Think of this as a flowchart where each box is a Python function (Node)
    and the arrows are logic (Edges).
    """
    
    def __init__(self, mcp_server_url: str = "http://localhost:8000"):
        self.mcp_url = mcp_server_url
        self.llm = Ollama(model="llama3.2:3b", base_url="http://localhost:11434")
        self.graph = self._build_graph()
    
    def _call_mcp(self, tool_name: str, **params) -> Dict:
        """
        Helper method to call the MCP Server (our backend tools).
        This enables the agent to "do" things like check stock or get pricing.
        """
        try:
            response = requests.post(
                f"{self.mcp_url}/execute/{tool_name}",
                json=params,
                timeout=10
            )
            response.raise_for_status()
            return response.json()['result']
        except Exception as e:
            print(f"❌ MCP Error: {e}")
            return {'error': str(e)}
    
    def _build_graph(self) -> StateGraph:
        """
        Build the LangGraph state machine.
        Defines the Nodes (steps) and the Edges (flow).
        """
        
        # Initialize the graph with our state schema (CommerceState)
        workflow = StateGraph(CommerceState)
        
        # 1. Define Nodes (The steps in our flowchart)
        workflow.add_node("context_analyzer", self.context_analyzer_node)   # Step 1: Gather Data
        workflow.add_node("strategy_selector", self.strategy_selector_node) # Step 2: Make Decision
        workflow.add_node("ui_orchestrator", self.ui_orchestrator_node)     # Step 3: Update UI
        workflow.add_node("execute_negotiation", self.execute_negotiation_node) # Step 4: Interact
        workflow.add_node("human_escalation", self.human_escalation_node)   # Step 5: Ask Human (if needed)
        
        # 2. Define Edges (The flow between steps)
        # Entry point: Where the graph starts
        workflow.set_entry_point("context_analyzer")
        
        # Normal flow: Context -> Strategy
        workflow.add_edge("context_analyzer", "strategy_selector")
        
        # Conditional flow: Strategy -> (UI OR Human)
        # This is where the graph branches based on logic
        workflow.add_conditional_edges(
            "strategy_selector",
            self.should_escalate, # The function that decides
            {
                "escalate": "human_escalation", # Return value "escalate" -> go to human_escalation node
                "continue": "ui_orchestrator"   # Return value "continue" -> go to ui_orchestrator node
            }
        )
        
        # Normal flow: UI -> Negotiation
        workflow.add_edge("ui_orchestrator", "execute_negotiation")
        
        # Conditional flow: Negotiation -> (END OR Human)
        workflow.add_conditional_edges(
            "execute_negotiation",
            self.check_completion,
            {
                "complete": END,                # Negotiation done -> Workflow finishes
                "escalate": "human_escalation"  # Something risky happened -> Ask human
            }
        )
        
        # If we went to human escalation, we end the workflow (for now)
        workflow.add_edge("human_escalation", END)
        
        # Compile the graph into a runnable executable
        return workflow.compile()
    
    # ========================================================================
    # NODE IMPLEMENTATIONS (The logic inside the boxes)
    # ========================================================================
    
    def context_analyzer_node(self, state: CommerceState) -> CommerceState:
        """
        Node 1: Gather user and product context.
        Calls MCP tools to get data from ClickHouse and Qdrant.
        """
        print("🔍 Context Analyzer: Gathering intelligence...")
        
        # Get user context from session
        if state.get('user_context') and state['user_context'].get('session_id'):
            session_id = state['user_context']['session_id']
            # Call MCP Tool: get_user_context
            user_context_data = self._call_mcp('get_user_context', session_id=session_id)
            
            # Update state with new data
            state['user_context'] = UserContext(
                session_id=session_id,
                user_id=user_context_data.get('user_id', 'unknown'),
                intent_score=user_context_data.get('intent_score', 0),
                archetype=user_context_data.get('archetype', 'new_visitor'),
                engagement_metrics=user_context_data.get('engagement_metrics', {}),
                confidence=user_context_data.get('confidence', 'low')
            )
        
        # Get product context
        if state.get('product_context') and state['product_context'].get('product_id'):
            product_id = state['product_context']['product_id']
            # Call multiple MCP tools in parallel (conceptually)
            product_data = self._call_mcp('get_product_details', product_id=product_id)
            demand_forecast = self._call_mcp('get_demand_forecast', product_id=product_id, horizon_days=7)
            similar_products = self._call_mcp('find_similar_products', product_id=product_id, limit=3)
            
            state['product_context'] = ProductContext(
                product_id=product_id,
                name=product_data.get('name', 'Unknown'),
                base_price=product_data.get('base_price', 0),
                current_stock=product_data.get('stock_quantity', 0),
                demand_forecast=demand_forecast.get('forecast', []),
                similar_products=similar_products.get('similar_products', [])
            )
        
        state['current_step'] = 'context_analyzed'
        state['messages'].append({
            'role': 'system',
            'content': f"Context gathered: User archetype is {state['user_context']['archetype']}, intent score {state['user_context']['intent_score']}"
        })
        
        return update_state_timestamp(state)
    
    def strategy_selector_node(self, state: CommerceState) -> CommerceState:
        """
        Node 2: Select the appropriate strategy based on context.
        This contains the business logic for how to treat the user.
        """
        print("🎯 Strategy Selector: Choosing approach...")
        
        user_ctx = state['user_context']
        product_ctx = state['product_context']
        
        # Decision logic
        if user_ctx['archetype'] == 'at_risk' and user_ctx['engagement_metrics'].get('cart_additions', 0) > 0:
            strategy = 'discount'
            reason = "User has items in cart but is stalling - offer incentive"
        elif user_ctx['archetype'] == 'researcher' and user_ctx['intent_score'] > 70:
            strategy = 'support'
            reason = "High-intent researcher - provide technical support"
        elif product_ctx['current_stock'] < 10:
            strategy = 'procurement'
            reason = "Low stock - trigger procurement workflow"
        elif user_ctx['intent_score'] > 60:
            strategy = 'discount'
            reason = "Engaged user - negotiate to close"
        else:
            strategy = 'upsell'
            reason = "Browser - show alternatives and build interest"
        
        state['selected_strategy'] = strategy
        state['current_step'] = 'strategy_selected'
        state['messages'].append({
            'role': 'system',
            'content': f"Strategy: {strategy}. Reason: {reason}"
        })
        
        # Check if high-value transaction needs approval
        if product_ctx['base_price'] > 2000:
            state['needs_human_approval'] = True
            state['approval_reason'] = f"High-value product (${product_ctx['base_price']})"
        
        return update_state_timestamp(state)
    
    def ui_orchestrator_node(self, state: CommerceState) -> CommerceState:
        """
        Node 3: Generate UI mutations based on strategy
        """
        print("🎨 UI Orchestrator: Designing interface...")
        
        archetype = state['user_context']['archetype']
        strategy = state['selected_strategy']
        
        # Determine UI components to show
        if archetype == 'researcher':
            layout_id = 'technical_deep_dive'
            components = ['TechnicalSpecs', 'CompatibilityChecker', 'SocialProof']
        elif archetype == 'impulse_buyer':
            layout_id = 'streamlined_checkout'
            components = ['ProductHighlights', 'FastCheckout', 'TrustBadges']
        elif archetype == 'at_risk':
            layout_id = 'retention_mode'
            components = ['NegotiationHUD', 'SocialProof', 'UrgencyTimer']
        else:
            layout_id = 'discovery_mode'
            components = ['ProductGrid', 'CategoryNav', 'FeaturedDeals']
        
        ui_update = UIUpdate(
            layout_id=layout_id,
            components=components,
            data={
                'archetype': archetype,
                'strategy': strategy,
                'product_id': state['product_context']['product_id']
            },
            timestamp=datetime.now().isoformat()
        )
        
        state['ui_updates'].append(ui_update)
        state['current_step'] = 'ui_updated'
        state['messages'].append({
            'role': 'system',
            'content': f"UI updated to {layout_id} with components: {', '.join(components)}"
        })
        
        return update_state_timestamp(state)
    
    def execute_negotiation_node(self, state: CommerceState) -> CommerceState:
        """
        Node 4: Execute the negotiation using CrewAI Swarm
        """
        print("💼 Executing Negotiation Swarm...")
        
        product_ctx = state['product_context']
        user_ctx = state['user_context']
        
        try:
            # Import Crew here to avoid circular imports / initialization issues if Ollama is down
            from .crews import NexusAgents, NegotiationCrew
            
            # Initialize the Multi-Agent System
            agents = NexusAgents(mcp_server_url=self.mcp_url)
            crew_factory = NegotiationCrew(agents)
            
            # Create the specific crew for this session
            crew = crew_factory.create_crew(
                product_id=product_ctx['product_id'],
                user_id=user_ctx['user_id'],
                session_id=user_ctx['session_id']
            )
            
            print(f"🤖 Kicking off Negotiation Crew with {len(crew.agents)} agents...")
            crew_result = crew.kickoff()
            
            # CrewAI returns a string (the final output of the last task)
            # In a real system, we'd parse this structured output or use structured OutputParsers
            # For this prototype, we treat the result as the reasoning/final offer description
            
            # Still get the price rec to ensure we have numbers for the UI
            price_rec = self._call_mcp(
                'get_price_recommendation',
                product_id=product_ctx['product_id'],
                user_id=user_ctx['user_id'],
                intent_score=user_ctx['intent_score']
            )
            
            final_price = price_rec.get('recommended_price', product_ctx['base_price'])
            discount = price_rec.get('discount_percent', 0)
            
            # Create negotiation state
            negotiation = NegotiationState(
                negotiation_id=f"NEG-{datetime.now().strftime('%Y%m%d%H%M%S')}",
                initial_price=product_ctx['base_price'],
                current_offer=final_price,
                counter_offers=[],
                discount_percent=discount,
                agent_reasoning=str(crew_result), # Use the Crew's full analysis as reasoning
                status='pending'
            )
            
            state['negotiation'] = negotiation
            state['current_step'] = 'negotiation_complete'
            state['messages'].append({
                'role': 'assistant',
                'content': f"My team has analyzed your request. We can offer this for ${final_price:.2f}. \n\n Analysis: {str(crew_result)[:200]}..."
            })
            
             # Check if needs escalation
            if final_price < product_ctx['base_price'] * 0.85:
                state['needs_human_approval'] = True
                state['approval_reason'] = f"Large discount ({discount}%) approved by CrewAI"
                
        except Exception as e:
            print(f"⚠️ CrewAI Execution Failed: {e}")
            print("Falling back to simple negotiation logic...")
            
            # Fallback logic (duplicate of previous simple logic)
            price_rec = self._call_mcp(
                'get_price_recommendation',
                product_id=product_ctx['product_id'],
                user_id=user_ctx['user_id'],
                intent_score=user_ctx['intent_score']
            )
            
            negotiation = NegotiationState(
                negotiation_id=f"NEG-{datetime.now().strftime('%Y%m%d%H%M%S')}",
                initial_price=product_ctx['base_price'],
                current_offer=price_rec.get('recommended_price', product_ctx['base_price']),
                counter_offers=[],
                discount_percent=price_rec.get('discount_percent', 0),
                agent_reasoning=f"Standard automated pricing (Fallback): {price_rec.get('reasoning')}",
                status='pending'
            )
            state['negotiation'] = negotiation
            state['current_step'] = 'negotiation_complete'
        
        return update_state_timestamp(state)
    
    def human_escalation_node(self, state: CommerceState) -> CommerceState:
        """
        Node 5: Pause for human approval
        """
        print("⚠️  Human Escalation Required")
        
        state['current_step'] = 'awaiting_approval'
        state['messages'].append({
            'role': 'system',
            'content': f"ESCALATED: {state['approval_reason']}. Awaiting human approval."
        })
        
        return update_state_timestamp(state)
    
    # ========================================================================
    # CONDITIONAL EDGE FUNCTIONS
    # ========================================================================
    
    def should_escalate(self, state: CommerceState) -> str:
        """Decide if we need human approval after strategy selection"""
        if state.get('needs_human_approval'):
            return "escalate"
        return "continue"
    
    def check_completion(self, state: CommerceState) -> str:
        """Check if negotiation is complete or needs escalation"""
        if state.get('needs_human_approval'):
            return "escalate"
        return "complete"
    
    # ========================================================================
    # PUBLIC API
    # ========================================================================
    
    def run(self, session_id: str, product_id: str, user_id: str = None) -> CommerceState:
        """
        Run the complete workflow
        """
        # Create initial state
        initial_state = CommerceState(
            user_context=UserContext(
                session_id=session_id,
                user_id=user_id or 'unknown',
                intent_score=0,
                archetype='new_visitor',
                engagement_metrics={},
                confidence='low'
            ),
            product_context=ProductContext(
                product_id=product_id,
                name='',
                base_price=0,
                current_stock=0,
                demand_forecast=[],
                similar_products=[]
            ),
            negotiation=None,
            ui_updates=[],
            current_step='initialize',
            selected_strategy=None,
            needs_human_approval=False,
            approval_reason=None,
            messages=[],
            workflow_id=f"WF-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            started_at=datetime.now().isoformat(),
            updated_at=datetime.now().isoformat()
        )
        
        # Run the graph
        print(f"\n{'='*60}")
        print(f"🚀 Starting Nexus-Commerce Workflow")
        print(f"   Session: {session_id}")
        print(f"   Product: {product_id}")
        print(f"{'='*60}\n")
        
        final_state = self.graph.invoke(initial_state)
        
        print(f"\n{'='*60}")
        print(f"✅ Workflow Complete")
        print(f"   Final Step: {final_state['current_step']}")
        print(f"   Strategy: {final_state['selected_strategy']}")
        if final_state.get('negotiation'):
            print(f"   Offer: ${final_state['negotiation']['current_offer']:.2f}")
        print(f"{'='*60}\n")
        
        return final_state


# Example usage
if __name__ == "__main__":
    graph = NexusGraph()
    
    # Run a sample workflow
    result = graph.run(
        session_id='SESS-RESEARCH-01',
        product_id='PROD-001',
        user_id='USER-101'
    )
    
    print("\n📊 Final State:")
    print(json.dumps({
        'workflow_id': result['workflow_id'],
        'archetype': result['user_context']['archetype'],
        'intent_score': result['user_context']['intent_score'],
        'strategy': result['selected_strategy'],
        'offer': result['negotiation']['current_offer'] if result.get('negotiation') else None,
        'ui_layout': result['ui_updates'][-1]['layout_id'] if result['ui_updates'] else None
    }, indent=2))
