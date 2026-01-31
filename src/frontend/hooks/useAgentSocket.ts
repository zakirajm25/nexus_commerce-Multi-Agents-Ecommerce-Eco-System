'use client';

import { useState, useEffect } from 'react';

interface LayoutUpdate {
    layout_id: string;
    components: string[];
    data: Record<string, any>;
}

export function useAgentSocket(sessionId: string) {
    const [isConnected, setIsConnected] = useState(false);
    const [layoutUpdate, setLayoutUpdate] = useState<LayoutUpdate | null>(null);
    const [messages, setMessages] = useState<Array<{ role: string, content: string }>>([]);

    useEffect(() => {
        // Simulate WebSocket connection
        // In production, this would be a real WebSocket to the backend
        setIsConnected(true);

        console.log(`🔌 Agent socket connected for session: ${sessionId}`);
    }, [sessionId]);

    const sendEvent = async (event: any) => {
        console.log('📤 Sending event:', event);

        // Simulate calling the backend graph
        setTimeout(async () => {
            try {
                // In production, this would trigger the LangGraph workflow
                // For demo, we'll simulate the response
                const mockLayoutUpdate: LayoutUpdate = {
                    layout_id: event.product_id === 'PROD-001' ? 'technical_deep_dive' : 'retention_mode',
                    components: event.product_id === 'PROD-001'
                        ? ['TechnicalSpecs', 'NegotiationHUD', 'SocialProof']
                        : ['NegotiationHUD', 'ProductHighlights', 'SocialProof'],
                    data: {
                        archetype: event.product_id === 'PROD-001' ? 'researcher' : 'at_risk',
                        product_id: event.product_id,
                        session_id: sessionId
                    }
                };

                setLayoutUpdate(mockLayoutUpdate);
                setMessages(prev => [...prev, {
                    role: 'system',
                    content: `Detected archetype: ${mockLayoutUpdate.data.archetype}`
                }]);
            } catch (error) {
                console.error('Error processing event:', error);
            }
        }, 1000);
    };

    return {
        isConnected,
        layoutUpdate,
        messages,
        sendEvent
    };
}
