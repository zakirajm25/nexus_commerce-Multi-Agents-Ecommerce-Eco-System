'use client';

import { Cpu, Zap, Gauge, Settings } from 'lucide-react';

export function TechnicalSpecs({ product_id }: { product_id: string }) {
    const specs = PRODUCT_SPECS[product_id] || {};

    return (
        <div className="glass rounded-lg p-6">
            <h3 className="text-xl font-semibold mb-4 flex items-center gap-2">
                <Settings className="w-5 h-5 text-primary" />
                Technical Specifications
            </h3>

            <div className="grid grid-cols-2 gap-4">
                {Object.entries(specs).map(([key, value]) => (
                    <div key={key} className="bg-black/20 rounded p-4">
                        <p className="text-xs text-muted-foreground mb-1 uppercase">{key.replace('_', ' ')}</p>
                        <p className="text-lg font-medium">{value as string}</p>
                    </div>
                ))}
            </div>
        </div>
    );
}

export function SocialProof() {
    return (
        <div className="glass rounded-lg p-6">
            <h3 className="text-lg font-semibold mb-4">Customer Reviews</h3>
            <div className="space-y-4">
                {REVIEWS.map((review, idx) => (
                    <div key={idx} className="bg-black/20 rounded p-4">
                        <div className="flex items-center gap-2 mb-2">
                            <div className="flex text-yellow-400">
                                {'★'.repeat(review.rating)}
                            </div>
                            <span className="text-sm text-muted-foreground">{review.author}</span>
                        </div>
                        <p className="text-sm">{review.text}</p>
                    </div>
                ))}
            </div>
        </div>
    );
}

export function CompatibilityChecker({ product_id }: { product_id: string }) {
    return (
        <div className="glass rounded-lg p-6">
            <h3 className="text-lg font-semibold mb-4">Compatibility Checker</h3>
            <p className="text-sm text-muted-foreground mb-4">
                This product is compatible with the following systems:
            </p>
            <div className="space-y-2">
                {['Standard 220V Systems', 'Industrial Control Panels', 'Modbus Networks'].map((item, idx) => (
                    <div key={idx} className="flex items-center gap-2 bg-green-500/10 border border-green-500/20 rounded p-3">
                        <div className="w-2 h-2 bg-green-500 rounded-full" />
                        <span className="text-sm">{item}</span>
                    </div>
                ))}
            </div>
        </div>
    );
}

export function ProductHighlights({ product_id }: { product_id: string }) {
    return (
        <div className="glass rounded-lg p-6">
            <h3 className="text-lg font-semibold mb-4">Product Highlights</h3>
            <div className="grid grid-cols-3 gap-4">
                <div className="text-center">
                    <Cpu className="w-8 h-8 mx-auto mb-2 text-primary" />
                    <p className="text-sm font-medium">Industrial Grade</p>
                </div>
                <div className="text-center">
                    <Zap className="w-8 h-8 mx-auto mb-2 text-primary" />
                    <p className="text-sm font-medium">High Efficiency</p>
                </div>
                <div className="text-center">
                    <Gauge className="w-8 h-8 mx-auto mb-2 text-primary" />
                    <p className="text-sm font-medium">Precision Control</p>
                </div>
            </div>
        </div>
    );
}

export function FastCheckout() {
    return (
        <div className="glass rounded-lg p-6">
            <h3 className="text-lg font-semibold mb-4">Quick Checkout</h3>
            <button className="w-full bg-primary hover:bg-primary/90 text-primary-foreground font-medium py-3 rounded-lg transition-all">
                Complete Purchase
            </button>
        </div>
    );
}

const PRODUCT_SPECS: Record<string, Record<string, string>> = {
    'PROD-001': {
        voltage: '220V',
        power: '5kW',
        rpm: '3000',
        torque: '16Nm'
    },
    'PROD-004': {
        pressure: '2000psi',
        flow_rate: '15L/min',
        power: '3HP'
    }
};

const REVIEWS = [
    { rating: 5, author: 'John D.', text: 'Excellent quality, exactly as described.' },
    { rating: 4, author: 'Sarah M.', text: 'Great product, fast shipping.' },
    { rating: 5, author: 'Mike R.', text: 'Perfect for industrial applications.' }
];
