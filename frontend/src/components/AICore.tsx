import { useStore } from '../store/useStore';

export default function AICore() {
  const { isVoiceActive, isConnected, systemStats } = useStore();

  const isProcessing = systemStats.cpu > 25; // Simulate core processing on CPU load

  return (
    <div
      style={{
        position: 'relative',
        width: '280px',
        height: '280px',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        margin: '0 auto',
      }}
    >
      {/* Outer Glow Shield */}
      <div
        className="hud-core-glow"
        style={{
          position: 'absolute',
          width: '270px',
          height: '270px',
          borderRadius: '50%',
          boxShadow: isVoiceActive
            ? '0 0 50px rgba(157, 0, 255, 0.3), inset 0 0 40px rgba(0, 240, 255, 0.2)'
            : '0 0 40px rgba(0, 240, 255, 0.2), inset 0 0 30px rgba(0, 240, 255, 0.15)',
          animation: isProcessing ? 'pulse-glow 0.8s infinite alternate' : 'pulse-glow 2.5s infinite alternate',
          pointerEvents: 'none',
        }}
      />

      {/* Rotating SVG Rings */}
      <svg
        width="100%"
        height="100%"
        viewBox="0 0 200 200"
        style={{
          position: 'absolute',
          transform: 'rotate(-90deg)',
          pointerEvents: 'none',
        }}
      >
        {/* Outer Tech Ring with thick sectors (clockwise) */}
        <circle
          cx="100"
          cy="100"
          r="96"
          fill="none"
          stroke="rgba(0, 240, 255, 0.08)"
          strokeWidth="1"
        />
        <circle
          cx="100"
          cy="100"
          r="96"
          fill="none"
          stroke="var(--primary)"
          strokeWidth="1.5"
          strokeDasharray="40 120 10 30"
          style={{
            transformOrigin: 'center',
            animation: 'spin-clockwise 18s linear infinite',
          }}
        />

        {/* Outer Ring 2: Dash Tick ring (counter-clockwise) */}
        <circle
          cx="100"
          cy="100"
          r="90"
          fill="none"
          stroke="var(--primary)"
          strokeWidth="2.5"
          strokeDasharray="4 12"
          opacity="0.6"
          style={{
            transformOrigin: 'center',
            animation: 'spin-counter 12s linear infinite',
          }}
        />

        {/* Medium Ring 3: Multi-segmented arcs */}
        <circle
          cx="100"
          cy="100"
          r="82"
          fill="none"
          stroke="var(--secondary)"
          strokeWidth="3.5"
          strokeDasharray="90 30 15 45 60 40"
          opacity="0.8"
          style={{
            transformOrigin: 'center',
            animation: isProcessing ? 'spin-clockwise 2s linear infinite' : 'spin-clockwise 8s linear infinite',
          }}
        />

        {/* Medium Ring 4: Fine Ticks (clockwise) */}
        <circle
          cx="100"
          cy="100"
          r="74"
          fill="none"
          stroke="rgba(0, 240, 255, 0.4)"
          strokeWidth="2"
          strokeDasharray="2 6 4 10"
          style={{
            transformOrigin: 'center',
            animation: 'spin-clockwise 20s linear infinite',
          }}
        />

        {/* Inner Ring 5: Dotted Radar Guides */}
        <circle
          cx="100"
          cy="100"
          r="66"
          fill="none"
          stroke="rgba(0, 240, 255, 0.2)"
          strokeWidth="1"
          strokeDasharray="1 4"
        />

        {/* Inner Ring 6: Thick processing sectors */}
        <circle
          cx="100"
          cy="100"
          r="58"
          fill="none"
          stroke={isVoiceActive ? 'var(--secondary)' : isProcessing ? 'var(--accent)' : 'var(--primary)'}
          strokeWidth="3"
          strokeDasharray="30 90"
          style={{
            transformOrigin: 'center',
            animation: isProcessing ? 'spin-counter 1.5s linear infinite' : 'spin-counter 5s linear infinite',
          }}
        />

        {/* HUD Scope Crosshair Lines */}
        <line x1="100" y1="4" x2="100" y2="15" stroke="rgba(0, 240, 255, 0.4)" strokeWidth="1" />
        <line x1="100" y1="185" x2="100" y2="196" stroke="rgba(0, 240, 255, 0.4)" strokeWidth="1" />
        <line x1="4" y1="100" x2="15" y2="100" stroke="rgba(0, 240, 255, 0.4)" strokeWidth="1" />
        <line x1="185" y1="100" x2="196" y2="100" stroke="rgba(0, 240, 255, 0.4)" strokeWidth="1" />

        {/* Concentric angle guides */}
        <path d="M 30,30 L 40,40" stroke="rgba(0, 240, 255, 0.2)" strokeWidth="1" />
        <path d="M 170,30 L 160,40" stroke="rgba(0, 240, 255, 0.2)" strokeWidth="1" />
        <path d="M 30,170 L 40,160" stroke="rgba(0, 240, 255, 0.2)" strokeWidth="1" />
        <path d="M 170,170 L 160,160" stroke="rgba(0, 240, 255, 0.2)" strokeWidth="1" />
      </svg>

      {/* Central Pulsing Holographic AI Core Orb */}
      <div
        className="hud-core-orb"
        style={{
          position: 'absolute',
          width: '100px',
          height: '100px',
          borderRadius: '50%',
          background: isVoiceActive
            ? 'radial-gradient(circle, rgba(157, 0, 255, 0.6) 0%, rgba(7, 9, 14, 0.95) 75%)'
            : isProcessing
            ? 'radial-gradient(circle, rgba(255, 0, 85, 0.5) 0%, rgba(7, 9, 14, 0.95) 75%)'
            : 'radial-gradient(circle, rgba(0, 240, 255, 0.4) 0%, rgba(7, 9, 14, 0.95) 75%)',
          border: isVoiceActive 
            ? '2px solid var(--secondary)' 
            : isProcessing
            ? '2px solid var(--accent)'
            : '2px solid var(--primary)',
          boxShadow: isVoiceActive
            ? '0 0 30px rgba(157, 0, 255, 0.6), inset 0 0 20px rgba(157, 0, 255, 0.4)'
            : isProcessing
            ? '0 0 30px rgba(255, 0, 85, 0.6), inset 0 0 20px rgba(255, 0, 85, 0.4)'
            : '0 0 25px rgba(0, 240, 255, 0.5), inset 0 0 15px rgba(0, 240, 255, 0.3)',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          animation: isProcessing ? 'core-pulse 0.6s infinite alternate' : 'core-pulse 2s infinite alternate',
          zIndex: 2,
        }}
      >
        <span 
          style={{ 
            fontFamily: 'var(--font-mono)', 
            fontSize: '0.7rem', 
            fontWeight: 800, 
            letterSpacing: '1.5px',
            color: isVoiceActive ? 'var(--secondary)' : isProcessing ? 'var(--accent)' : 'var(--primary)',
            textShadow: '0 0 6px rgba(0, 240, 255, 0.6)',
          }}
        >
          {isVoiceActive ? 'LISTENING' : isProcessing ? 'BUSY' : 'STANDBY'}
        </span>
        <span style={{ fontSize: '0.55rem', color: 'var(--text-muted)', marginTop: '2px', letterSpacing: '0.5px' }}>
          {isConnected ? 'SYS_LINK_OK' : 'LINK_OFFLINE'}
        </span>
      </div>

      {/* HUD Orbit Satellite Circles */}
      <div 
        style={{ 
          position: 'absolute', 
          top: '20px', 
          left: '-20px', 
          width: '40px', 
          height: '40px',
          borderRadius: '50%',
          border: '1px dashed rgba(0, 240, 255, 0.4)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          animation: 'spin-clockwise 6s linear infinite'
        }}
      >
        <div style={{ width: '24px', height: '24px', borderRadius: '50%', border: '1px solid var(--primary)', opacity: 0.6 }} />
        <div style={{ position: 'absolute', top: 0, width: '4px', height: '4px', borderRadius: '50%', background: 'var(--primary)' }} />
      </div>

      <div 
        style={{ 
          position: 'absolute', 
          bottom: '20px', 
          right: '-20px', 
          width: '40px', 
          height: '40px',
          borderRadius: '50%',
          border: '1px dashed rgba(157, 0, 255, 0.4)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          animation: 'spin-counter 8s linear infinite'
        }}
      >
        <div style={{ width: '20px', height: '20px', borderRadius: '50%', border: '1px solid var(--secondary)', opacity: 0.6 }} />
        <div style={{ position: 'absolute', bottom: 0, width: '4px', height: '4px', borderRadius: '50%', background: 'var(--secondary)' }} />
      </div>
    </div>
  );
}
