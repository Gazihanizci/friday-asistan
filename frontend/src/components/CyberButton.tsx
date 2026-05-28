import React from 'react';

interface CyberButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  children: React.ReactNode;
  variant?: 'cyan' | 'purple' | 'accent' | 'success';
  glow?: boolean;
}

export default function CyberButton({ 
  children, 
  variant = 'cyan', 
  glow = true, 
  className = '', 
  style,
  ...props 
}: CyberButtonProps) {
  
  const getColors = () => {
    switch (variant) {
      case 'purple':
        return {
          primary: 'var(--secondary)',
          glow: 'var(--secondary-glow)',
          bg: 'rgba(157, 0, 255, 0.08)',
          bgHover: 'rgba(157, 0, 255, 0.15)',
        };
      case 'accent':
        return {
          primary: 'var(--accent)',
          glow: 'var(--accent-glow)',
          bg: 'rgba(255, 0, 85, 0.08)',
          bgHover: 'rgba(255, 0, 85, 0.15)',
        };
      case 'success':
        return {
          primary: 'var(--success)',
          glow: 'rgba(0, 255, 170, 0.3)',
          bg: 'rgba(0, 255, 170, 0.08)',
          bgHover: 'rgba(0, 255, 170, 0.15)',
        };
      case 'cyan':
      default:
        return {
          primary: 'var(--primary)',
          glow: 'var(--primary-glow)',
          bg: 'rgba(0, 240, 255, 0.08)',
          bgHover: 'rgba(0, 240, 255, 0.15)',
        };
    }
  };

  const colors = getColors();

  return (
    <button
      className={`cyber-button ${className}`}
      style={{
        position: 'relative',
        padding: '10px 20px',
        fontFamily: 'var(--font-mono)',
        fontSize: '0.8rem',
        fontWeight: 'bold',
        textTransform: 'uppercase',
        letterSpacing: '2px',
        color: '#fff',
        background: colors.bg,
        border: `1px solid ${colors.primary}`,
        borderRadius: '4px',
        cursor: 'pointer',
        outline: 'none',
        overflow: 'hidden',
        transition: 'all 0.2s ease-in-out',
        boxShadow: glow ? `0 0 10px ${colors.glow}` : 'none',
        display: 'inline-flex',
        alignItems: 'center',
        justifyContent: 'center',
        gap: '8px',
        ...style,
      }}
      {...props}
    >
      {/* Background slide/glitch on hover */}
      <span 
        className="cyber-button-glitch-bg"
        style={{
          position: 'absolute',
          top: 0,
          left: '-100%',
          width: '100%',
          height: '100%',
          background: `linear-gradient(90deg, transparent, ${colors.primary}, transparent)`,
          transition: 'all 0.4s ease',
          zIndex: 0,
          opacity: 0.3
        }}
      />
      
      {/* Decorative corner dots */}
      <span className="cyber-button-dot top-left" style={{ position: 'absolute', top: '2px', left: '2px', width: '3px', height: '3px', background: colors.primary }} />
      <span className="cyber-button-dot bottom-right" style={{ position: 'absolute', bottom: '2px', right: '2px', width: '3px', height: '3px', background: colors.primary }} />

      <span style={{ zIndex: 1, display: 'flex', alignItems: 'center', gap: '8px' }}>
        {children}
      </span>
    </button>
  );
}
