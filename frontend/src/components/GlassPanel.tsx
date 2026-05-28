import React from 'react';

interface GlassPanelProps {
  children: React.ReactNode;
  title?: string;
  className?: string;
  style?: React.CSSProperties;
  cornerTag?: string;
}

export default function GlassPanel({ children, title, className = '', style, cornerTag }: GlassPanelProps) {
  return (
    <div
      className={`glass-panel cyber-panel ${className}`}
      style={{
        position: 'relative',
        background: 'rgba(5, 10, 20, 0.45)',
        backdropFilter: 'blur(16px)',
        border: '1px solid rgba(0, 240, 255, 0.15)',
        borderRadius: '12px',
        boxShadow: '0 8px 32px 0 rgba(0, 0, 0, 0.6), inset 0 0 15px rgba(0, 240, 255, 0.05)',
        overflow: 'hidden',
        transition: 'all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1)',
        display: 'flex',
        flexDirection: 'column',
        ...style,
      }}
    >
      {/* HUD scanline effect on hover */}
      <div className="cyber-panel-scanlines" />

      {/* Cybernetic Corner Brackets */}
      <div className="cyber-corner top-left" />
      <div className="cyber-corner top-right" />
      <div className="cyber-corner bottom-left" />
      <div className="cyber-corner bottom-right" />

      {/* Panel Header */}
      {title && (
        <div
          className="cyber-panel-header"
          style={{
            padding: '12px 18px',
            borderBottom: '1px solid rgba(0, 240, 255, 0.15)',
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            background: 'rgba(0, 240, 255, 0.02)',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            {/* Blinking HUD node dot */}
            <span 
              className="hud-node-dot"
              style={{
                width: '6px',
                height: '6px',
                borderRadius: '50%',
                background: 'var(--primary)',
                boxShadow: '0 0 8px var(--primary)',
                display: 'inline-block',
              }}
            />
            <h3
              style={{
                fontSize: '0.85rem',
                fontWeight: 700,
                color: '#fff',
                letterSpacing: '1.5px',
                textTransform: 'uppercase',
                fontFamily: 'var(--font-sans)',
                margin: 0,
                textShadow: '0 0 8px rgba(0, 240, 255, 0.3)'
              }}
            >
              {title}
            </h3>
          </div>
          {cornerTag && (
            <span
              style={{
                fontFamily: 'var(--font-mono)',
                fontSize: '0.7rem',
                color: 'var(--primary)',
                opacity: 0.8,
                letterSpacing: '1px',
                background: 'rgba(0, 240, 255, 0.08)',
                padding: '2px 6px',
                borderRadius: '3px',
                border: '1px solid rgba(0, 240, 255, 0.2)',
              }}
            >
              {cornerTag}
            </span>
          )}
        </div>
      )}

      {/* Panel Body */}
      <div
        className="cyber-panel-body"
        style={{
          padding: '16px',
          flexGrow: 1,
          display: 'flex',
          flexDirection: 'column',
          overflow: 'hidden',
          zIndex: 1,
        }}
      >
        {children}
      </div>
    </div>
  );
}
