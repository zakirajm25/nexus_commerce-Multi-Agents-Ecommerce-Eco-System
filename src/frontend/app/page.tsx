'use client';

import { useState, useEffect } from 'react';
import { ComponentRegistry } from '@/components/ComponentRegistry';
import { useAgentSocket } from '@/hooks/useAgentSocket';
import { Loader2 } from 'lucide-react';

export default function Home() {
    const [sessionId] = useState(`SESS-${Date.now()}`);
    const [selectedProduct, setSelectedProduct] = useState<string | null>(null);

    const {
        isConnected,
        layoutUpdate,
        messages,
        sendEvent
    } = useAgentSocket(sessionId);

    // Simulate user selecting a product
    const handleProductSelect = (productId: string) => {
        setSelectedProduct(productId);

        // Send product view event
        sendEvent({
            event_type: 'product_view',
            product_id: productId,
            session_id: sessionId,
            user_id: 'USER-DEMO',
            timestamp: new Date().toISOString()
        });
    };

    return (
        <main className="min-h-screen bg-gradient-to-br from-slate-950 via-blue-950 to-slate-900">
            {/* Header */}
            <header className="border-b border-white/10 glass">
                <div className="container mx-auto px-6 py-4">
                    <div className="flex items-center justify-between">
                        <h1 className="text-2xl font-bold gradient-text">
                            Nexus Commerce
                        </h1>
                        <div className="flex items-center gap-4">
                            <div className="flex items-center gap-2">
                                <div className={`w-2 h-2 rounded-full ${isConnected ? 'bg-green-500' : 'bg-red-500'} animate-pulse`} />
                                <span className="text-sm text-muted-foreground">
                                    {isConnected ? 'AI Connected' : 'Connecting...'}
                                </span>
                            </div>
                            <span className="text-xs text-muted-foreground">
                                Session: {sessionId.slice(0, 12)}...
                            </span>
                        </div>
                    </div>
                </div>
            </header>

            <div className="container mx-auto px-6 py-12">
                {/* Hero Section */}
                <div className="text-center mb-16">
                    <h2 className="text-5xl font-bold mb-4 bg-gradient-to-r from-blue-400 to-purple-600 bg-clip-text text-transparent">
                        Autonomous Commerce Platform
                    </h2>
                    <p className="text-xl text-muted-foreground max-w-2xl mx-auto">
                        Experience AI-powered negotiations, real-time intent detection, and dynamic interfaces
                        that adapt to your behavior.
                    </p>
                </div>

                {/* Product Grid */}
                {!selectedProduct && (
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-12">
                        {DEMO_PRODUCTS.map((product) => (
                            <div
                                key={product.id}
                                onClick={() => handleProductSelect(product.id)}
                                className="glass rounded-lg p-6 cursor-pointer hover:bg-white/10 transition-all duration-300 hover:scale-105"
                            >
                                <div className="aspect-square bg-gradient-to-br from-blue-500/20 to-purple-500/20 rounded-lg mb-4 flex items-center justify-center">
                                    <span className="text-6xl">{product.icon}</span>
                                </div>
                                <h3 className="text-lg font-semibold mb-2">{product.name}</h3>
                                <p className="text-sm text-muted-foreground mb-4">{product.category}</p>
                                <div className="flex items-center justify-between">
                                    <span className="text-2xl font-bold text-primary">${product.price}</span>
                                    <span className="text-xs text-muted-foreground">{product.stock} in stock</span>
                                </div>
                            </div>
                        ))}
                    </div>
                )}

                {/* Dynamic UI Area */}
                {selectedProduct && layoutUpdate && (
                    <div className="space-y-6">
                        <button
                            onClick={() => setSelectedProduct(null)}
                            className="text-sm text-muted-foreground hover:text-foreground mb-4"
                        >
                            ← Back to products
                        </button>

                        {/* Render dynamic components based on agent decisions */}
                        <ComponentRegistry
                            layoutId={layoutUpdate.layout_id}
                            components={layoutUpdate.components}
                            data={{
                                ...layoutUpdate.data,
                                product_id: selectedProduct,
                                session_id: sessionId
                            }}
                        />
                    </div>
                )}

                {/* Loading State */}
                {selectedProduct && !layoutUpdate && (
                    <div className="flex flex-col items-center justify-center py-20">
                        <Loader2 className="w-12 h-12 animate-spin text-primary mb-4" />
                        <p className="text-muted-foreground">AI is analyzing your intent...</p>
                    </div>
                )}

                {/* Agent Messages */}
                {messages.length > 0 && (
                    <div className="mt-12 glass rounded-lg p-6">
                        <h3 className="text-lg font-semibold mb-4">Agent Activity</h3>
                        <div className="space-y-2">
                            {messages.slice(-5).map((msg, idx) => (
                                <div key={idx} className="text-sm">
                                    <span className="text-primary font-medium">{msg.role}:</span>{' '}
                                    <span className="text-muted-foreground">{msg.content}</span>
                                </div>
                            ))}
                        </div>
                    </div>
                )}
            </div>

            {/* Footer */}
            <footer className="border-t border-white/10 mt-20">
                <div className="container mx-auto px-6 py-8 text-center text-sm text-muted-foreground">
                    <p>Nexus Commerce - Autonomous Retail Ecosystem © 2026</p>
                    <p className="mt-2">Powered by LangGraph, CrewAI, Temporal.io, and ClickHouse</p>
                </div>
            </footer>
        </main>
    );
}

const DEMO_PRODUCTS = [
    {
        id: 'PROD-001',
        name: 'Industrial Servo Motor X500',
        category: 'Motors',
        price: 1299.99,
        stock: 45,
        icon: '⚙️'
    },
    {
        id: 'PROD-004',
        name: 'Hydraulic Pump HP-2000',
        category: 'Hydraulics',
        price: 2499.99,
        stock: 12,
        icon: '🔧'
    },
    {
        id: 'PROD-005',
        name: 'Smart PLC Controller',
        category: 'Electronics',
        price: 899.99,
        stock: 34,
        icon: '🖥️'
    },
    {
        id: 'PROD-007',
        name: 'Variable Frequency Drive',
        category: 'Electronics',
        price: 1599.99,
        stock: 28,
        icon: '⚡'
    },
    {
        id: 'PROD-003',
        name: 'CNC Router Bit Kit Pro',
        category: 'Tools',
        price: 249.99,
        stock: 67,
        icon: '🔩'
    },
    {
        id: 'PROD-009',
        name: 'Rotary Encoder Absolute',
        category: 'Sensors',
        price: 449.99,
        stock: 52,
        icon: '📡'
    }
];
