"""
Nexus-Commerce MCP Server
Provides standardized tools for AI agents to interact with the commerce system.
This server follows the Model Context Protocol (MCP) pattern.
"""

import asyncio
import json
from typing import Any, Dict, List, Optional
from datetime import datetime, timedelta

# Database Drivers
import clickhouse_connect  # For high-speed analytics queries
from qdrant_client import QdrantClient  # For vector similarity search (AI memory)
from qdrant_client.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue
from qdrant_client.http.exceptions import UnexpectedResponse  # Used to handle "Collection already exists" errors
import duckdb  # For local feature storage (fast, in-process SQL)

# MCP SDK (simplified for prototype - in production use official mcp package)
# This Base Class defines the structure that all tools must follow
class MCPTool:
    def __init__(self, name: str, description: str, parameters: Dict):
        self.name = name
        self.description = description
        self.parameters = parameters
        
    async def execute(self, **kwargs) -> Any:
        raise NotImplementedError

class CommerceServer:
    """
    Main MCP Server class.
    It manages database connections and registers all available tools.
    """
    
    def __init__(self):
        # 1. Connect to Analytics Database (ClickHouse)
        # Stores user events, sales history, and product catalogs
        self.clickhouse = clickhouse_connect.get_client(
            host='localhost',
            port=8123,
            username='default',
            password='nexus2026',
            database='nexus'
        )
        
        # 2. Connect to Vector Database (Qdrant)
        # Stores product embeddings for semantic search (finding similar items)
        self.qdrant = QdrantClient(host='localhost', port=6333)
        
        # 3. Connect to Local Feature Store (DuckDB)
        # Stores pre-computed features for ML models
        self.duckdb_conn = duckdb.connect('data/features.duckdb')
        
        # Initialize Qdrant collection for products
        self._init_qdrant()
        
        # Register tools
        self.tools = self._register_tools()
    
    def _init_qdrant(self):
        """
        Initialize Qdrant collection for product embeddings.
        This handles the idempotent creation (checks if it exists first).
        """
        try:
            # Check if collection already exists
            self.qdrant.get_collection('products')
        except Exception:
            try:
                # If not, create it with Cosine similarity for matching
                self.qdrant.create_collection(
                    collection_name='products',
                    vectors_config=VectorParams(size=384, distance=Distance.COSINE)
                )
                print("Created Qdrant collection: products")
            except UnexpectedResponse as e:
                # Handle race condition where collection was created in parallel
                if e.status_code == 409:
                    print("Qdrant collection 'products' already exists")
                else:
                    raise e
            except Exception as e:
                # Fallback for other potential errors (like connection issues)
                if "already exists" in str(e) or "Conflict" in str(e):
                     print("Qdrant collection 'products' already exists")
                else:
                     raise e
    
    def _register_tools(self) -> List[MCPTool]:
        """
        Register all available MCP tools.
        These tools are exposed to the AI agent.
        """
        return [
            QueryStockTool(self),           # Check inventory
            GetUserContextTool(self),       # Get user intent/history
            FindSimilarProductsTool(self),  # Vector search
            GetPriceRecommendationTool(self), # Dynamic pricing
            ExecuteOrderTool(self),         # Place orders
            GetDemandForecastTool(self),    # Predict demand
            GetProductDetailsTool(self)     # Get specs
        ]
    
    def get_tool_manifest(self) -> List[Dict]:
        """Return tool definitions for MCP discovery (JSON format)"""
        return [
            {
                'name': tool.name,
                'description': tool.description,
                'parameters': tool.parameters
            }
            for tool in self.tools
        ]
    
    async def execute_tool(self, tool_name: str, **kwargs) -> Any:
        """
        Dynamic tool execution dispatcher.
        Finds the tool by name and runs its execute() method.
        """
        for tool in self.tools:
            if tool.name == tool_name:
                return await tool.execute(**kwargs)
        raise ValueError(f"Tool not found: {tool_name}")


class QueryStockTool(MCPTool):
    """
    Tool to check inventory levels in ClickHouse.
    """
    def __init__(self, server: CommerceServer):
        super().__init__(
            name='query_stock',
            description='Check current inventory levels for a product',
            parameters={
                'product_id': {'type': 'string', 'required': True, 'description': 'Product ID to check'}
            }
        )
        self.server = server
    
    async def execute(self, product_id: str) -> Dict:
        result = self.server.clickhouse.query(
            f"SELECT product_id, name, stock_quantity, base_price FROM products WHERE product_id = '{product_id}'"
        )
        
        if result.row_count == 0:
            return {'error': 'Product not found'}
        
        row = result.first_row
        return {
            'product_id': row[0],
            'name': row[1],
            'stock_quantity': row[2],
            'base_price': row[3],
            'in_stock': row[2] > 0
        }


class GetUserContextTool(MCPTool):
    def __init__(self, server: CommerceServer):
        super().__init__(
            name='get_user_context',
            description='Retrieve user intent score and behavioral archetype',
            parameters={
                'session_id': {'type': 'string', 'required': True, 'description': 'User session ID'}
            }
        )
        self.server = server
    
    async def execute(self, session_id: str) -> Dict:
        result = self.server.clickhouse.query(
            f"""
            SELECT 
                session_id,
                user_id,
                session_duration_seconds,
                intent_score,
                archetype,
                spec_expansions,
                product_comparisons,
                cart_additions
            FROM user_intent_summaries 
            WHERE session_id = '{session_id}'
            """
        )
        
        if result.row_count == 0:
            return {
                'session_id': session_id,
                'intent_score': 0,
                'archetype': 'new_visitor',
                'confidence': 'low'
            }
        
        row = result.first_row
        return {
            'session_id': row[0],
            'user_id': row[1],
            'session_duration': row[2],
            'intent_score': row[3],
            'archetype': row[4],
            'engagement_metrics': {
                'spec_expansions': row[5],
                'product_comparisons': row[6],
                'cart_additions': row[7]
            },
            'confidence': 'high' if row[2] > 60 else 'medium'
        }


class FindSimilarProductsTool(MCPTool):
    def __init__(self, server: CommerceServer):
        super().__init__(
            name='find_similar_products',
            description='Find similar products using vector similarity search',
            parameters={
                'product_id': {'type': 'string', 'required': True},
                'limit': {'type': 'integer', 'required': False, 'default': 5}
            }
        )
        self.server = server
    
    async def execute(self, product_id: str, limit: int = 5) -> Dict:
        # For prototype, return category-based similar products
        # In production, this would use actual embeddings
        result = self.server.clickhouse.query(
            f"""
            SELECT p2.product_id, p2.name, p2.base_price, p2.category
            FROM products p1
            JOIN products p2 ON p1.category = p2.category
            WHERE p1.product_id = '{product_id}' AND p2.product_id != '{product_id}'
            LIMIT {limit}
            """
        )
        
        similar_products = [
            {
                'product_id': row[0],
                'name': row[1],
                'price': row[2],
                'category': row[3],
                'similarity_score': 0.85 - (i * 0.1)  # Mock similarity
            }
            for i, row in enumerate(result.result_rows)
        ]
        
        return {
            'query_product_id': product_id,
            'similar_products': similar_products,
            'count': len(similar_products)
        }


class GetPriceRecommendationTool(MCPTool):
    def __init__(self, server: CommerceServer):
        super().__init__(
            name='get_price_recommendation',
            description='Get ML-based price recommendation for a user',
            parameters={
                'product_id': {'type': 'string', 'required': True},
                'user_id': {'type': 'string', 'required': True},
                'intent_score': {'type': 'number', 'required': False}
            }
        )
        self.server = server
    
    async def execute(self, product_id: str, user_id: str, intent_score: Optional[float] = None) -> Dict:
        # Get base price
        product = self.server.clickhouse.query(
            f"SELECT base_price, cost FROM products WHERE product_id = '{product_id}'"
        ).first_row
        
        if not product:
            return {'error': 'Product not found'}
        
        base_price = product[0]
        cost = product[1]
        min_margin = 0.05  # 5% minimum margin
        
        # Calculate dynamic discount based on intent
        if intent_score is None:
            intent_score = 50  # Default
        
        # Higher intent = less discount needed
        max_discount = max(0, (100 - intent_score) / 10)  # 0-10% range
        
        # Ensure minimum margin
        min_price = cost * (1 + min_margin)
        recommended_price = max(min_price, base_price * (1 - max_discount / 100))
        
        return {
            'product_id': product_id,
            'base_price': base_price,
            'recommended_price': round(recommended_price, 2),
            'discount_percent': round((1 - recommended_price / base_price) * 100, 2),
            'reasoning': f"Intent score: {intent_score}/100. Higher intent users need less incentive.",
            'margin_safe': recommended_price >= min_price
        }


class GetDemandForecastTool(MCPTool):
    def __init__(self, server: CommerceServer):
        super().__init__(
            name='get_demand_forecast',
            description='Get demand forecast for a product',
            parameters={
                'product_id': {'type': 'string', 'required': True},
                'horizon_days': {'type': 'integer', 'required': False, 'default': 7}
            }
        )
        self.server = server
    
    async def execute(self, product_id: str, horizon_days: int = 7) -> Dict:
        # Simplified forecast using recent sales trend
        result = self.server.clickhouse.query(
            f"""
            SELECT 
                toDate(sale_date) as date,
                sum(quantity) as daily_sales
            FROM sales_history
            WHERE product_id = '{product_id}'
                AND sale_date >= now() - INTERVAL 30 DAY
            GROUP BY date
            ORDER BY date DESC
            """
        )
        
        if result.row_count == 0:
            return {'error': 'No historical data', 'forecast': []}
        
        # Calculate moving average
        recent_sales = [row[1] for row in result.result_rows[:7]]
        avg_daily_sales = sum(recent_sales) / len(recent_sales) if recent_sales else 0
        
        # Simple forecast (in production, use TFT)
        forecast = [
            {
                'date': (datetime.now() + timedelta(days=i)).strftime('%Y-%m-%d'),
                'predicted_quantity': round(avg_daily_sales * (1 + (i * 0.02)), 1),  # Slight upward trend
                'confidence': 'medium'
            }
            for i in range(1, horizon_days + 1)
        ]
        
        return {
            'product_id': product_id,
            'forecast_horizon_days': horizon_days,
            'avg_recent_daily_sales': round(avg_daily_sales, 2),
            'forecast': forecast
        }


class GetProductDetailsTool(MCPTool):
    def __init__(self, server: CommerceServer):
        super().__init__(
            name='get_product_details',
            description='Get complete product information including technical specs',
            parameters={
                'product_id': {'type': 'string', 'required': True}
            }
        )
        self.server = server
    
    async def execute(self, product_id: str) -> Dict:
        result = self.server.clickhouse.query(
            f"""
            SELECT 
                product_id, name, category, base_price, cost, 
                stock_quantity, supplier_id, technical_specs
            FROM products 
            WHERE product_id = '{product_id}'
            """
        )
        
        if result.row_count == 0:
            return {'error': 'Product not found'}
        
        row = result.first_row
        return {
            'product_id': row[0],
            'name': row[1],
            'category': row[2],
            'base_price': row[3],
            'cost': row[4],
            'stock_quantity': row[5],
            'supplier_id': row[6],
            'technical_specs': json.loads(row[7]) if row[7] else {},
            'in_stock': row[5] > 0
        }


class ExecuteOrderTool(MCPTool):
    def __init__(self, server: CommerceServer):
        super().__init__(
            name='execute_order',
            description='Process an order (requires human approval for high-value transactions)',
            parameters={
                'user_id': {'type': 'string', 'required': True},
                'product_id': {'type': 'string', 'required': True},
                'quantity': {'type': 'integer', 'required': True},
                'agreed_price': {'type': 'number', 'required': True}
            }
        )
        self.server = server
    
    async def execute(self, user_id: str, product_id: str, quantity: int, agreed_price: float) -> Dict:
        # Check stock
        stock_result = self.server.clickhouse.query(
            f"SELECT stock_quantity FROM products WHERE product_id = '{product_id}'"
        )
        
        if stock_result.row_count == 0:
            return {'error': 'Product not found', 'status': 'failed'}
        
        available_stock = stock_result.first_row[0]
        
        if available_stock < quantity:
            return {
                'error': 'Insufficient stock',
                'status': 'failed',
                'available': available_stock,
                'requested': quantity
            }
        
        # Calculate total
        total_amount = agreed_price * quantity
        
        # Check if needs human approval
        needs_approval = total_amount > 5000
        
        if needs_approval:
            return {
                'status': 'pending_approval',
                'order_id': f"ORD-{datetime.now().strftime('%Y%m%d%H%M%S')}",
                'total_amount': total_amount,
                'message': 'High-value transaction requires human approval'
            }
        
        # Process order (simplified - in production, use proper transaction)
        order_id = f"ORD-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        return {
            'status': 'confirmed',
            'order_id': order_id,
            'product_id': product_id,
            'quantity': quantity,
            'unit_price': agreed_price,
            'total_amount': total_amount,
            'estimated_delivery': (datetime.now() + timedelta(days=3)).strftime('%Y-%m-%d')
        }


# FastAPI server wrapper
if __name__ == "__main__":
    from fastapi import FastAPI, HTTPException
    from fastapi.middleware.cors import CORSMiddleware
    import uvicorn
    
    app = FastAPI(title="Nexus-Commerce MCP Server")
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    server = CommerceServer()
    
    @app.get("/tools")
    async def list_tools():
        """List all available MCP tools"""
        return {"tools": server.get_tool_manifest()}
    
    @app.post("/execute/{tool_name}")
    async def execute_tool(tool_name: str, params: Dict[str, Any]):
        """Execute an MCP tool"""
        try:
            result = await server.execute_tool(tool_name, **params)
            return {"success": True, "result": result}
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))
    
    print("🚀 Nexus-Commerce MCP Server starting...")
    print("📡 Available at: http://localhost:8000")
    print(f"🔧 Registered {len(server.tools)} tools")
    
    uvicorn.run(app, host="0.0.0.0", port=8000)
