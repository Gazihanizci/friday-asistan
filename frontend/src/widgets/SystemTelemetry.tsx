import { Cpu, HardDrive, Database, Globe, Layers } from 'lucide-react';
import { useStore } from '../store/useStore';

export default function SystemTelemetry() {
  const { systemStats } = useStore();

  const getStrokeDash = (pct: number, radius = 28) => {
    const circ = 2 * Math.PI * radius;
    const offset = circ - (pct / 100) * circ;
    return { strokeDasharray: `${circ}`, strokeDashoffset: `${offset}` };
  };

  const renderGauge = (pct: number, color: string, label: string, icon: React.ReactNode, subtext?: string) => {
    return (
      <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '6px' }}>
        <div style={{ position: 'relative', width: '74px', height: '74px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          {/* Decorative outer spinning dash ring for each gauge */}
          <svg 
            width="74" 
            height="74" 
            style={{ 
              position: 'absolute', 
              animation: 'spin-clockwise 15s linear infinite',
              opacity: 0.25 
            }}
          >
            <circle cx="37" cy="37" r="33" fill="none" stroke={color} strokeWidth="1" strokeDasharray="3 8" />
          </svg>

          <svg width="74" height="74" style={{ transform: 'rotate(-90deg)' }}>
            <circle cx="37" cy="37" r="28" fill="none" stroke="rgba(255,255,255,0.02)" strokeWidth="4.5" />
            <circle 
              cx="37" 
              cy="37" 
              r="28" 
              fill="none" 
              stroke={color} 
              strokeWidth="5"
              strokeLinecap="round"
              style={{
                transition: 'stroke-dashoffset 0.8s cubic-bezier(0.4, 0, 0.2, 1)',
                ...getStrokeDash(pct, 28)
              }}
            />
          </svg>
          <div 
            style={{ 
              position: 'absolute', 
              top: '50%', 
              left: '50%', 
              transform: 'translate(-50%, -50%)', 
              display: 'flex', 
              flexDirection: 'column', 
              alignItems: 'center',
              color: '#fff',
              fontSize: '0.8rem',
              fontFamily: 'var(--font-mono)',
              fontWeight: 'bold'
            }}
          >
            {icon}
            <span style={{ fontSize: '0.65rem', marginTop: '1px' }}>{pct}%</span>
          </div>
        </div>
        <span style={{ fontSize: '0.6rem', fontFamily: 'var(--font-mono)', letterSpacing: '1px', color: 'var(--text-muted)', fontWeight: 'bold' }}>{label}</span>
        {subtext && <span style={{ fontSize: '0.5rem', fontFamily: 'var(--font-mono)', color: 'rgba(255,255,255,0.3)', marginTop: '-4px' }}>{subtext}</span>}
      </div>
    );
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '16px', height: '100%', justifyContent: 'space-around' }}>
      
      {/* Grid of 5 Concentric Telemetry Gauges */}
      <div 
        style={{ 
          display: 'grid', 
          gridTemplateColumns: 'repeat(3, 1fr)', 
          gap: '12px 6px',
          alignItems: 'center', 
          justifyContent: 'center',
          paddingBottom: '8px'
        }}
      >
        {renderGauge(systemStats.cpu, 'var(--primary)', 'CPU', <Cpu size={13} style={{ color: 'var(--primary)' }} />, 'SYS_LOAD')}
        {renderGauge(systemStats.memory, 'var(--secondary)', 'RAM', <Database size={13} style={{ color: 'var(--secondary)' }} />, 'MEM_USED')}
        {renderGauge(systemStats.disk, 'var(--accent)', 'DISK', <HardDrive size={13} style={{ color: 'var(--accent)' }} />, 'STORAGE')}
      </div>

      <div 
        style={{ 
          display: 'flex', 
          justifyContent: 'space-around', 
          alignItems: 'center', 
          borderTop: '1px solid rgba(0,240,255,0.08)',
          paddingTop: '14px',
          paddingBottom: '4px'
        }}
      >
        {renderGauge(65, 'var(--success)', 'NET', <Globe size={13} style={{ color: 'var(--success)' }} />, '48.2 MB/s')}
        {renderGauge(88, 'var(--primary)', 'AGENTS', <Layers size={13} style={{ color: 'var(--primary)' }} />, '5 ACTIVE')}
      </div>

      {/* Mini scope graphic in place of plain text chart */}
      <div 
        style={{ 
          display: 'flex', 
          alignItems: 'center', 
          justifyContent: 'center',
          padding: '8px 0',
          borderTop: '1px solid rgba(0,240,255,0.08)'
        }}
      >
        <svg width="240" height="34" viewBox="0 0 240 34">
          <circle cx="120" cy="17" r="15" fill="none" stroke="rgba(0, 240, 255, 0.15)" strokeWidth="1" strokeDasharray="3 3" className="spin" style={{ animationDuration: '6s' }} />
          <circle cx="120" cy="17" r="10" fill="none" stroke="rgba(157, 0, 255, 0.15)" strokeWidth="1" strokeDasharray="2 4" className="spin" style={{ animationDirection: 'reverse', animationDuration: '4s' }} />
          <circle cx="120" cy="17" r="3" fill="var(--primary)" opacity="0.3" />
          
          <line x1="10" y1="17" x2="95" y2="17" stroke="rgba(0, 240, 255, 0.15)" strokeWidth="1" strokeDasharray="5 5" />
          <line x1="145" y1="17" x2="230" y2="17" stroke="rgba(0, 240, 255, 0.15)" strokeWidth="1" strokeDasharray="5 5" />
          
          <circle cx="50" cy="17" r="2" fill="var(--primary)" opacity="0.5" />
          <circle cx="190" cy="17" r="2" fill="var(--secondary)" opacity="0.5" />
        </svg>
      </div>

    </div>
  );
}
