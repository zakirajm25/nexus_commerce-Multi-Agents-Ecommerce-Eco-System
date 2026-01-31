'use client';

import { useState, useEffect, useRef } from 'react';
import { Loader2, Sparkles, TrendingDown } from 'lucide-react';

/**
 * NegotiationHUD Component Props
 * 
 * @property {string} product_id - The unique identifier for the product being negotiated
 * @property {string} session_id - The user's current session ID for tracking intent
 * @property {string} archetype - User's behavioral archetype (researcher, impulse_buyer, at_risk, browser)
 */
interface NegotiationHUDProps {
    product_id: string;
    session_id: string;
    archetype?: string;
}

/**
 * NegotiationHUD - Interactive AI Price Negotiation Interface
 * 
 * This component creates a live chat interface where an AI agent negotiates prices
 * with users in real-time. The agent analyzes user intent, calculates optimal pricing,
 * and presents personalized offers with clear reasoning.
 * 
 * Key Features:
 * - Real-time agent communication with animated messages
 * - Dynamic price calculations based on user archetype and intent score
 * - Visual offer cards with discount breakdowns
 * - Acceptance flow for completing negotiations
 * 
 * Architecture:
 * - Communicates with MCP server (http://localhost:8000) for price recommendations
 * - Uses intent scores from ClickHouse analytics to determine discount levels
 * - Implements a conversational UI to build trust and engagement
 * 
 * @component
 */
export function NegotiationHUD({ product_id, session_id, archetype }: NegotiationHUDProps) {
    // ============================================================================
    // STATE MANAGEMENT
    // ============================================================================

    /** Track if the agent is currently processing a negotiation */
    const [isNegotiating, setIsNegotiating] = useState(false);

    /** Store the final offer from the MCP pricing engine */
    const [offer, setOffer] = useState<any>(null);

    /** Message interface */
    interface Message {
        role: 'agent' | 'user' | 'system';
        content: string;
    }

    /** Agent Step interface for observability */
    interface AgentStep {
        name: string;
        status: 'pending' | 'active' | 'completed';
        details?: string;
    }

    /** Conversation messages */
    const [messages, setMessages] = useState<Message[]>([]);

    /** User input state */
    const [inputValue, setInputValue] = useState('');

    /** Agent workflow steps for visibility */
    const [agentSteps, setAgentSteps] = useState<AgentStep[]>([
        { name: 'Context Analyzer', status: 'pending', details: 'Gathering user & product data' },
        { name: 'Strategy Selector', status: 'pending', details: 'Choosing negotiation approach' },
        { name: 'Pricing Engine', status: 'pending', details: 'Calculating dynamic discount' },
        { name: 'Negotiation Agent', status: 'pending', details: 'Formulating offer' }
    ]);

    // ============================================================================
    // NEGOTIATION WORKFLOW
    // ============================================================================

    /**
     * Trigger negotiation when component mounts or product changes
     * This simulates the agent "waking up" to analyze the user and product
     */
    useEffect(() => {
        // Trigger negotiation workflow
        startNegotiation();
    }, [product_id]);

    /**
     * Start Negotiation Workflow
     * 
     * This function orchestrates the multi-step negotiation process:
     * 1. Announce the agent is analyzing the user
     * 2. Simulate "thinking time" for realistic UX
     * 3. Call the MCP server to get ML-based price recommendation
     * 4. Present the offer to the user
     * 
     * Flow:
     * - Initial message (analyzing profile)
     * - Wait 1.5s (simulated AI processing)
     * - Second message (calculating price)
     * - Wait 1.5s (simulated ML inference)
     * - Fetch price from MCP server
     * - Display final offer
     */
    const updateStep = (index: number, status: 'active' | 'completed') => {
        setAgentSteps(prev => prev.map((step, i) => i === index ? { ...step, status } : step));
    };

    const startNegotiation = async () => {
        setIsNegotiating(true);
        // Reset steps
        setAgentSteps(prev => prev.map(s => ({ ...s, status: 'pending' })));

        // Step 1: Context Analyzer
        updateStep(0, 'active');
        setMessages([{ role: 'agent', content: 'Activating Context Analyzer...' }]);
        await new Promise(resolve => setTimeout(resolve, 1000));
        updateStep(0, 'completed');

        // Step 2: Strategy Selector
        updateStep(1, 'active');
        setMessages(prev => [...prev, { role: 'system', content: `Strategy: ${archetype === 'researcher' ? 'Technical Support' : 'Dynamic Discounting'}` }]);
        await new Promise(resolve => setTimeout(resolve, 1000));
        updateStep(1, 'completed');

        // Step 3: Pricing Engine
        updateStep(2, 'active');
        setMessages(prev => [...prev, { role: 'agent', content: 'Calculating optimal price...' }]);

        try {
            const response = await fetch('http://localhost:8000/execute/get_price_recommendation', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    product_id,
                    user_id: 'USER-DEMO',
                    intent_score: archetype === 'researcher' ? 85 : archetype === 'impulse_buyer' ? 45 : 60
                })
            });

            const data = await response.json();
            setOffer(data.result);
            updateStep(2, 'completed');

            // Step 4: Negotiation Agent
            updateStep(3, 'active');
            setMessages(prev => [...prev, {
                role: 'agent',
                content: `I've prepared a special offer for you! ${data.result.reasoning}`
            }]);
            updateStep(3, 'completed');

        } catch (error) {
            console.error('Negotiation error:', error);
            setMessages(prev => [...prev, { role: 'system', content: 'Error connecting to pricing engine' }]);
        }

        setIsNegotiating(false);
    };

    const handleSend = () => {
        if (!inputValue.trim()) return;

        const userMsg = inputValue;
        setMessages(prev => [...prev, { role: 'user', content: userMsg }]);
        setInputValue('');

        // Simple mock response logic for prototype interactivity
        setIsNegotiating(true);
        setTimeout(() => {
            let response = "I understand. Let me check what I can do.";
            if (userMsg.toLowerCase().includes('expensive')) {
                response = "I hear you. This price reflects the premium materials, but I might be able to offer free shipping?";
            } else if (userMsg.toLowerCase().includes('shipping')) {
                response = "I can definitely include expedited shipping with this order.";
            } else if (userMsg.toLowerCase().includes('thanks') || userMsg.toLowerCase().includes('ok')) {
                response = "You're welcome! Click the accept button whenever you're ready.";
            }

            setMessages(prev => [...prev, { role: 'agent', content: response }]);
            setIsNegotiating(false);
        }, 1000);
    };

    /**
     * Handle Offer Acceptance
     * 
     * When user clicks "Accept Offer":
     * 1. Add user's acceptance to conversation
     * 2. Show agent confirmation message
     * 3. In production, this would trigger order processing workflow
     */
    const handleAccept = () => {
        setMessages(prev => [...prev, {
            role: 'user',
            content: 'Accepted offer'
        }, {
            role: 'agent',
            content: '🎉 Excellent! Processing your order now...'
        }]);

        // TODO: In production, trigger execute_order MCP tool
        // TODO: Start Temporal workflow for order fulfillment
    };

    // ============================================================================
    // RENDER
    // ============================================================================

    return (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* LEFT: Agent Workflow Observability */}
            <div className="lg:col-span-1 glass rounded-lg p-6 h-fit">
                <h3 className="text-sm font-semibold text-muted-foreground uppercase tracking-wider mb-4">
                    Agent Workflow
                </h3>
                <div className="space-y-4">
                    {agentSteps.map((step, idx) => (
                        <div key={idx} className="relative pl-6 pb-4 border-l border-white/10 last:pb-0">
                            <div className={`absolute left-[-5px] top-0 w-2.5 h-2.5 rounded-full ${step.status === 'completed' ? 'bg-green-500' :
                                step.status === 'active' ? 'bg-blue-500 animate-pulse' :
                                    'bg-white/20'
                                }`} />
                            <h4 className={`text-sm font-medium ${step.status === 'pending' ? 'text-muted-foreground' : 'text-foreground'
                                }`}>
                                {step.name}
                            </h4>
                            <p className="text-xs text-muted-foreground mt-1">
                                {step.details}
                            </p>
                            {step.status === 'active' && (
                                <Loader2 className="w-3 h-3 animate-spin text-blue-500 mt-2" />
                            )}
                        </div>
                    ))}
                </div>
            </div>

            {/* RIGHT: Chat Interface */}
            <div className="lg:col-span-2 glass rounded-lg p-6 flex flex-col h-[600px]">
                {/* Agent Header */}
                <div className="flex items-center gap-3 mb-6 pb-4 border-b border-white/10">
                    <div className="w-12 h-12 rounded-full bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center">
                        <Sparkles className="w-6 h-6" />
                    </div>
                    <div>
                        <h3 className="text-lg font-semibold">AI Negotiation Agent</h3>
                        <p className="text-sm text-muted-foreground">Finding you the best price...</p>
                    </div>
                </div>

                {/* Messages Area */}
                <div className="flex-1 overflow-y-auto space-y-4 mb-4 pr-2">
                    {messages.map((msg, idx) => (
                        <div
                            key={idx}
                            className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
                        >
                            <div
                                className={`max-w-[80%] rounded-lg p-3 ${msg.role === 'agent'
                                    ? 'bg-primary/20 text-primary-foreground'
                                    : msg.role === 'user'
                                        ? 'bg-secondary text-secondary-foreground'
                                        : 'bg-muted text-muted-foreground text-xs italic'
                                    }`}
                            >
                                <p className="text-sm">{msg.content}</p>
                            </div>
                        </div>
                    ))}
                    {isNegotiating && (
                        <div className="flex items-center gap-2 text-muted-foreground">
                            <Loader2 className="w-4 h-4 animate-spin" />
                            <span className="text-sm">Agent is thinking...</span>
                        </div>
                    )}
                </div>

                {/* Offer Card (if available) */}
                {offer && (
                    <div className="bg-gradient-to-br from-green-500/10 to-blue-500/10 border border-green-500/20 rounded-lg p-4 mb-4">
                        <div className="flex items-center justify-between">
                            <div>
                                <span className="text-2xl font-bold text-green-400">
                                    ${offer.recommended_price}
                                </span>
                                <span className="text-sm text-muted-foreground line-through ml-2">
                                    ${offer.base_price}
                                </span>
                            </div>
                            <div className="flex items-center gap-2 bg-green-500/20 px-3 py-1 rounded-full">
                                <TrendingDown className="w-4 h-4 text-green-400" />
                                <span className="text-sm font-medium text-green-400">
                                    {offer.discount_percent}% OFF
                                </span>
                            </div>
                        </div>
                        <p className="text-xs text-muted-foreground mt-2">{offer.reasoning}</p>
                    </div>
                )}

                {/* Input Area */}
                <div className="flex gap-2 pt-4 border-t border-white/10">
                    <input
                        type="text"
                        value={inputValue}
                        onChange={(e) => setInputValue(e.target.value)}
                        onKeyDown={(e) => e.key === 'Enter' && handleSend()}
                        placeholder="Ask for a better price or shipping..."
                        className="flex-1 bg-black/20 border border-white/10 rounded-lg px-4 py-2 text-sm focus:outline-none focus:border-primary transition-colors"
                        disabled={isNegotiating}
                    />
                    <button
                        onClick={handleSend}
                        disabled={!inputValue.trim() || isNegotiating}
                        className="bg-primary hover:bg-primary/90 text-primary-foreground px-4 py-2 rounded-lg text-sm font-medium transition-colors disabled:opacity-50"
                    >
                        Send
                    </button>
                    {offer && (
                        <button
                            onClick={handleAccept}
                            className="bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded-lg text-sm font-medium transition-colors"
                        >
                            Accept
                        </button>
                    )}
                </div>
            </div>
        </div>
    );
}
