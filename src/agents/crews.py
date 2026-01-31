"""
CrewAI Agent Definitions for Nexus-Commerce
Specialized agents for different commercial tasks
"""

import os
import json
from typing import List, Dict, Any
import requests

from crewai import Agent, Task, Crew, Process
from langchain_community.llms import Ollama


class MCPToolWrapper:
    """Wrapper to make MCP tools compatible with CrewAI"""
    
    def __init__(self, mcp_server_url: str = "http://localhost:8000"):
        self.mcp_server_url = mcp_server_url
    
    def call_tool(self, tool_name: str, **params) -> Dict:
        """Call an MCP tool"""
        try:
            response = requests.post(
                f"{self.mcp_server_url}/execute/{tool_name}",
                json=params,
                timeout=10
            )
            response.raise_for_status()
            return response.json()['result']
        except Exception as e:
            return {'error': str(e)}


class NexusAgents:
    """Factory for creating Nexus-Commerce agents"""
    
    def __init__(self, mcp_server_url: str = "http://localhost:8000"):
        self.mcp = MCPToolWrapper(mcp_server_url)
        
        # Initialize LLM (Ollama with Llama 3.2)
        self.llm = Ollama(
            model="llama3.2:3b",
            base_url="http://localhost:11434"
        )
    
    def create_scout_agent(self) -> Agent:
        """
        The Scout: Research Expert
        Specializes in finding products, alternatives, and gathering market intelligence
        """
        return Agent(
            role='Product Research Specialist',
            goal='Find the best products and alternatives that match customer needs',
            backstory="""You are an expert product researcher with deep knowledge of 
            industrial equipment and components. You excel at finding alternatives, 
            comparing specifications, and identifying the best value propositions. 
            You have access to the complete product catalog and can analyze technical 
            specifications to find perfect matches.""",
            verbose=True,
            allow_delegation=False,
            llm=self.llm
        )
    
    def create_negotiator_agent(self) -> Agent:
        """
        The Negotiator: B2B Sales Specialist
        Handles price negotiations with customers
        """
        return Agent(
            role='Sales Negotiation Specialist',
            goal='Maximize revenue while ensuring customer satisfaction through fair pricing',
            backstory="""You are a seasoned B2B sales negotiator with 15 years of 
            experience in industrial equipment sales. You understand customer psychology, 
            price elasticity, and how to structure win-win deals. You never go below 
            the minimum margin requirements, but you know when a strategic discount 
            can secure a high-value customer. You use data-driven insights about 
            customer intent and lifetime value to make pricing decisions.""",
            verbose=True,
            allow_delegation=False,
            llm=self.llm
        )
    
    def create_quality_analyst_agent(self) -> Agent:
        """
        The Quality Analyst: Validator
        Ensures all deals meet business rules and quality standards
        """
        return Agent(
            role='Quality Assurance Analyst',
            goal='Validate all transactions against business rules and prevent financial errors',
            backstory="""You are a meticulous quality analyst with a background in 
            finance and operations. Your job is to be the final checkpoint before 
            any deal is executed. You verify that margins are safe, stock is available, 
            supplier ratings are acceptable, and all business rules are followed. 
            You have the authority to reject any deal that doesn't meet standards, 
            regardless of how eager the sales team is to close it.""",
            verbose=True,
            allow_delegation=False,
            llm=self.llm
        )
    
    def create_ui_orchestrator_agent(self) -> Agent:
        """
        The UI Orchestrator: UX Specialist
        Decides what UI components to show based on user archetype
        """
        return Agent(
            role='User Experience Orchestrator',
            goal='Create the optimal interface for each user based on their behavior and intent',
            backstory="""You are a UX specialist who understands that different users 
            need different interfaces. Researchers need detailed specs and comparison tools. 
            Impulse buyers need streamlined checkout. At-risk users need reassurance and 
            incentives. You dynamically adjust the interface to match user psychology.""",
            verbose=True,
            allow_delegation=False,
            llm=self.llm
        )


class ProcurementCrew:
    """
    Procurement Crew: Handles supplier research and purchasing
    """
    
    def __init__(self, agents: NexusAgents):
        self.agents = agents
        self.mcp = agents.mcp
    
    def create_crew(self, product_id: str, required_quantity: int) -> Crew:
        """Create a procurement crew for a specific product"""
        
        scout = self.agents.create_scout_agent()
        negotiator = self.agents.create_negotiator_agent()
        analyst = self.agents.create_quality_analyst_agent()
        
        # Task 1: Research alternative suppliers
        research_task = Task(
            description=f"""Research alternative suppliers for product {product_id}. 
            We need {required_quantity} units. Find at least 3 suppliers and compare:
            - Price per unit
            - Shipping time
            - Supplier rating
            - Total cost including shipping
            
            Use the MCP tools to check current stock and similar products.""",
            agent=scout,
            expected_output="A list of 3 supplier options with detailed comparison"
        )
        
        # Task 2: Negotiate best price
        negotiation_task = Task(
            description=f"""Based on the supplier research, negotiate the best price 
            for {required_quantity} units. Aim for at least 5% below the average market price. 
            Consider bulk discounts and long-term partnership incentives.""",
            agent=negotiator,
            expected_output="Negotiated price and terms with the best supplier"
        )
        
        # Task 3: Validate the deal
        validation_task = Task(
            description="""Validate the negotiated deal:
            - Verify the supplier has good ratings (>4.0/5.0)
            - Ensure shipping time is acceptable (<7 days)
            - Confirm the price maintains minimum 5% margin
            - Check for any red flags
            
            Approve or reject the deal with clear reasoning.""",
            agent=analyst,
            expected_output="Approval decision with detailed reasoning"
        )
        
        return Crew(
            agents=[scout, negotiator, analyst],
            tasks=[research_task, negotiation_task, validation_task],
            process=Process.sequential,
            verbose=True
        )


class NegotiationCrew:
    """
    Negotiation Crew: Handles customer price negotiations
    """
    
    def __init__(self, agents: NexusAgents):
        self.agents = agents
        self.mcp = agents.mcp
    
    def create_crew(self, product_id: str, user_id: str, session_id: str) -> Crew:
        """Create a negotiation crew for a customer"""
        
        scout = self.agents.create_scout_agent()
        negotiator = self.agents.create_negotiator_agent()
        analyst = self.agents.create_quality_analyst_agent()
        
        # Get context from MCP
        user_context = self.mcp.call_tool('get_user_context', session_id=session_id)
        product_details = self.mcp.call_tool('get_product_details', product_id=product_id)
        price_rec = self.mcp.call_tool('get_price_recommendation', 
                                       product_id=product_id, 
                                       user_id=user_id,
                                       intent_score=user_context.get('intent_score', 50))
        
        # Task 1: Analyze customer and product fit
        analysis_task = Task(
            description=f"""Analyze this customer and product:
            
            Customer Profile:
            - Intent Score: {user_context.get('intent_score', 'unknown')}
            - Archetype: {user_context.get('archetype', 'unknown')}
            - Session Duration: {user_context.get('session_duration', 0)} seconds
            
            Product:
            - {product_details.get('name', 'Unknown')}
            - Base Price: ${product_details.get('base_price', 0)}
            - Stock: {product_details.get('stock_quantity', 0)} units
            
            Determine if this customer is a good fit and what approach to take.""",
            agent=scout,
            expected_output="Customer analysis and recommended negotiation strategy"
        )
        
        # Task 2: Create offer
        offer_task = Task(
            description=f"""Create a price offer based on the analysis.
            
            ML Recommendation:
            - Recommended Price: ${price_rec.get('recommended_price', 0)}
            - Suggested Discount: {price_rec.get('discount_percent', 0)}%
            - Reasoning: {price_rec.get('reasoning', '')}
            
            Create an offer that balances profit with conversion probability.
            Include clear reasoning for the customer.""",
            agent=negotiator,
            expected_output="Final price offer with customer-facing reasoning"
        )
        
        # Task 3: Validate offer
        validation_task = Task(
            description=f"""Validate the price offer:
            - Base Price: ${product_details.get('base_price', 0)}
            - Cost: ${product_details.get('cost', 0)}
            - Minimum Margin: 5%
            
            Ensure the offer maintains profitability and follows business rules.""",
            agent=analyst,
            expected_output="Validation result with approval/rejection"
        )
        
        return Crew(
            agents=[scout, negotiator, analyst],
            tasks=[analysis_task, offer_task, validation_task],
            process=Process.sequential,
            verbose=True
        )


# Example usage
if __name__ == "__main__":
    # Initialize agents
    agents = NexusAgents()
    
    # Create and run a negotiation crew
    neg_crew_factory = NegotiationCrew(agents)
    crew = neg_crew_factory.create_crew(
        product_id='PROD-001',
        user_id='USER-101',
        session_id='SESS-RESEARCH-01'
    )
    
    print("🤖 Starting Negotiation Crew...")
    result = crew.kickoff()
    print("\n✅ Crew Result:")
    print(result)
