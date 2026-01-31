"""
Temporal.io Workflow for Nexus-Commerce
Provides durable execution for long-running agent workflows.
Temporal ensures that even if the server crashes, the workflow resumes exactly where it left off.
"""

import asyncio
from datetime import timedelta
from typing import Dict, Any

# Temporal SDK imports
# @activity.defn: Defines a task that does the actual work (can fail and be retried)
# @workflow.defn: Defines the orchestration logic (must be deterministic)
from temporalio import workflow, activity
from temporalio.client import Client
from temporalio.worker import Worker

# Import the LangGraph orchestrator

# ============================================================================
# ACTIVITIES (The actual work)
# Activities are where we interact with the outside world (API calls, DB access, CPU heavy tasks).
# They are not deterministic and can be retried on failure.
# ============================================================================

@activity.defn
async def execute_langgraph_workflow(session_id: str, product_id: str, user_id: str) -> Dict[str, Any]:
    """
    Activity: Run the LangGraph workflow.
    This executes the AI Agent logic (Plan -> Reason -> Act).
    
    Why is this an Activity?
    1. It involves external API calls (LLM, Databases).
    2. It can be long-running.
    3. If it fails (e.g., LLM timeout), we want Temporal to retry it automatically.
    """
    activity.logger.info(f"Executing LangGraph for session {session_id}, product {product_id}")
    
    try:
        # Import inside activity to avoid Temporal sandbox restrictions.
        # Temporal workflows utilize a restricted environment (sandbox) to ensure determinism.
        # Importing complex libraries like LangGraph/LangChain globally can trigger
        # "imports are not deterministic" or "restricted module" errors.
        # By importing inside the activity (which runs outside the sandbox), we bypass this.
        import sys
        import os
        sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
        from agents.graph import NexusGraph
        
        graph = NexusGraph()
        result = graph.run(session_id=session_id, product_id=product_id, user_id=user_id)
        
        # Convert to serializable dict
        return {
            'workflow_id': result['workflow_id'],
            'status': result['current_step'],
            'strategy': result['selected_strategy'],
            'needs_approval': result.get('needs_human_approval', False),
            'negotiation': result.get('negotiation'),
            'ui_updates': result.get('ui_updates', []),
            'messages': result.get('messages', [])
        }
    except Exception as e:
        activity.logger.error(f"LangGraph execution failed: {e}")
        raise


@activity.defn
async def send_approval_request(workflow_id: str, reason: str, offer_details: Dict) -> None:
    """
    Activity: Send approval request to human manager.
    In a real system, this would send an Email, Slack message, or Push Notification.
    """
    activity.logger.info(f"📧 Sending approval request for workflow {workflow_id}")
    activity.logger.info(f"   Reason: {reason}")
    activity.logger.info(f"   Offer: ${offer_details.get('current_offer', 0):.2f}")
    
    # In production: send to Slack, email, or War Room dashboard
    print(f"\n{'='*60}")
    print(f"⚠️  APPROVAL REQUIRED")
    print(f"   Workflow: {workflow_id}")
    print(f"   Reason: {reason}")
    print(f"   Offer: ${offer_details.get('current_offer', 0):.2f}")
    print(f"   Discount: {offer_details.get('discount_percent', 0):.1f}%")
    print(f"{'='*60}\n")


@activity.defn
async def finalize_order(order_details: Dict) -> Dict[str, Any]:
    """
    Activity: Finalize the order in the system.
    Updates databases, decrements inventory, and triggers shipping.
    """
    activity.logger.info(f"Finalizing order for product {order_details.get('product_id')}")
    
    # In production: update inventory, create invoice, trigger fulfillment
    return {
        'order_id': f"ORD-{order_details.get('workflow_id', 'unknown')}",
        'status': 'confirmed',
        'estimated_delivery': '2026-01-24'  # 7 days from now
    }


# ============================================================================
# WORKFLOW (The durable orchestration)
# Workflows define the sequence of steps. They must be DETERMINISTIC.
# No random numbers, no system time (use workflow.now()), no threading, no direct I/O.
# ============================================================================

@workflow.defn
class CommerceWorkflow:
    """
    Durable workflow for autonomous commerce.
    This workflow can run for hours or days waiting for human input without losing state.
    """
    
    @workflow.run
    async def run(self, session_id: str, product_id: str, user_id: str) -> Dict[str, Any]:
        """
        Main workflow execution method.
        """
        workflow.logger.info(f"Starting Commerce Workflow for session {session_id}")
        
        # Step 1: Execute the LangGraph agents
        # We use execute_activity to run the non-deterministic code
        workflow_result = await workflow.execute_activity(
            execute_langgraph_workflow,
            args=[session_id, product_id, user_id],
            start_to_close_timeout=timedelta(minutes=5), # Timeout if activity takes too long
            retry_policy={
                'maximum_attempts': 3,              # Retry up to 3 times on failure
                'initial_interval': timedelta(seconds=1),
                'maximum_interval': timedelta(seconds=10),
                'backoff_coefficient': 2.0          # Exponential backoff (1s, 2s, 4s)
            }
        )
        
        # Step 2: Check if human approval is needed based on agent's output
        if workflow_result.get('needs_approval'):
            workflow.logger.info("Human approval required, sending request...")
            
            # Send approval request notification
            await workflow.execute_activity(
                send_approval_request,
                args=[
                    workflow_result['workflow_id'],
                    workflow_result.get('approval_reason', 'Unknown'),
                    workflow_result.get('negotiation', {})
                ],
                start_to_close_timeout=timedelta(seconds=30)
            )
            
            # Wait for approval (with timeout)
            # In production, this would wait for a signal from the War Room
            workflow.logger.info("Waiting for approval (simulated 10s timeout)...")
            
            try:
                # Wait for approval signal (or timeout after 10 seconds for demo)
                approval = await workflow.wait_condition(
                    lambda: False,  # In production: check approval signal
                    timeout=timedelta(seconds=10)
                )
            except asyncio.TimeoutError:
                workflow.logger.warning("Approval timeout - auto-rejecting for safety")
                return {
                    'status': 'rejected',
                    'reason': 'Approval timeout',
                    'workflow_result': workflow_result
                }
        
        # Step 3: Finalize the order
        if workflow_result.get('negotiation'):
            order_result = await workflow.execute_activity(
                finalize_order,
                args=[{
                    'workflow_id': workflow_result['workflow_id'],
                    'product_id': product_id,
                    'user_id': user_id,
                    'price': workflow_result['negotiation']['current_offer']
                }],
                start_to_close_timeout=timedelta(seconds=30)
            )
            
            return {
                'status': 'completed',
                'workflow_result': workflow_result,
                'order_result': order_result
            }
        
        return {
            'status': 'completed',
            'workflow_result': workflow_result
        }


# ============================================================================
# WORKER SETUP
# ============================================================================

async def run_worker():
    """
    Start the Temporal worker
    This worker executes the workflows and activities
    """
    # Connect to Temporal server
    client = await Client.connect("localhost:7233")
    
    # Create worker
    worker = Worker(
        client,
        task_queue="nexus-commerce-queue",
        workflows=[CommerceWorkflow],
        activities=[
            execute_langgraph_workflow,
            send_approval_request,
            finalize_order
        ]
    )
    
    print("🔧 Temporal Worker started")
    print("   Task Queue: nexus-commerce-queue")
    print("   Listening for workflows...")
    
    # Run the worker
    await worker.run()


async def start_workflow_example():
    """
    Example: Start a workflow from a client
    """
    # Connect to Temporal
    client = await Client.connect("localhost:7233")
    
    # Start workflow
    handle = await client.start_workflow(
        CommerceWorkflow.run,
        args=["SESS-RESEARCH-01", "PROD-001", "USER-101"],
        id=f"commerce-workflow-{asyncio.get_event_loop().time()}",
        task_queue="nexus-commerce-queue"
    )
    
    print(f"🚀 Started workflow: {handle.id}")
    
    # Wait for result
    result = await handle.result()
    print(f"✅ Workflow completed: {result}")
    
    return result


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "worker":
        # Run as worker
        asyncio.run(run_worker())
    else:
        # Run example workflow
        asyncio.run(start_workflow_example())
