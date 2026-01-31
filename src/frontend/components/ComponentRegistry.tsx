'use client';

import { TechnicalSpecs, SocialProof, CompatibilityChecker, ProductHighlights, FastCheckout } from './UIComponents';
import { NegotiationHUD } from './NegotiationHUD';

interface ComponentRegistryProps {
    layoutId: string;
    components: string[];
    data: Record<string, any>;
}

const COMPONENT_MAP: Record<string, React.ComponentType<any>> = {
    TechnicalSpecs,
    NegotiationHUD,
    SocialProof,
    CompatibilityChecker,
    ProductHighlights,
    FastCheckout
};

export function ComponentRegistry({ layoutId, components, data }: ComponentRegistryProps) {
    return (
        <div className="space-y-6">
            {/* Layout Header */}
            <div className="glass rounded-lg p-4">
                <div className="flex items-center gap-2">
                    <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse" />
                    <span className="text-sm text-muted-foreground">
                        AI detected your archetype: <span className="text-primary font-medium">{data.archetype}</span>
                    </span>
                    <span className="text-xs text-muted-foreground ml-auto">
                        Layout: {layoutId}
                    </span>
                </div>
            </div>

            {/* Dynamic Components */}
            {components.map((componentName, index) => {
                const Component = COMPONENT_MAP[componentName];

                if (!Component) {
                    return (
                        <div key={index} className="glass rounded-lg p-6">
                            <p className="text-muted-foreground">Component "{componentName}" not found</p>
                        </div>
                    );
                }

                return <Component key={index} {...data} />;
            })}
        </div>
    );
}
