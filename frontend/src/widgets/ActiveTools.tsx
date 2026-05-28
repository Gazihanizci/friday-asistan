import { Sliders, Shield, Laptop, Volume2, Folder, Terminal, Cpu } from 'lucide-react';

export default function ActiveTools() {
  const tools = [
    { name: 'browser_open', short: 'BO', permission: 'LOW', color: 'var(--primary)', icon: <Laptop size={14} /> },
    { name: 'volume_set', short: 'VS', permission: 'LOW', color: 'var(--primary)', icon: <Volume2 size={14} /> },
    { name: 'file_operation', short: 'FO', permission: 'MEDIUM', color: 'var(--secondary)', icon: <Folder size={14} /> },
    { name: 'system_command', short: 'SC', permission: 'HIGH', color: 'var(--accent)', icon: <Terminal size={14} /> },
    { name: 'developer_control', short: 'DC', permission: 'HIGH', color: 'var(--accent)', icon: <Cpu size={14} /> }
  ];

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '10px', height: '100%' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '8px', borderBottom: '1px solid rgba(0, 240, 255, 0.08)', paddingBottom: '8px', marginBottom: '4px' }}>
        <Sliders size={14} style={{ color: 'var(--primary)' }} />
        <span style={{ fontSize: '0.7rem', fontFamily: 'var(--font-mono)', letterSpacing: '1px', color: 'var(--text-muted)' }}>
          RESOURCE_RING_NODES
        </span>
      </div>

      {/* Grid of Circular Tools */}
      <div 
        style={{ 
          display: 'grid', 
          gridTemplateColumns: 'repeat(3, 1fr)', 
          gap: '12px 6px', 
          justifyContent: 'center',
          alignItems: 'center',
          paddingTop: '8px'
        }}
      >
        {tools.map((tool, idx) => (
          <div 
            key={idx} 
            title={`${tool.name} [${tool.permission}]`}
            style={{ 
              display: 'flex', 
              flexDirection: 'column', 
              alignItems: 'center', 
              gap: '6px',
              position: 'relative'
            }}
          >
            <div 
              style={{ 
                position: 'relative', 
                width: '54px', 
                height: '54px', 
                borderRadius: '50%', 
                border: `1.5px solid rgba(${tool.permission === 'HIGH' ? '255,0,85' : tool.permission === 'MEDIUM' ? '157,0,255' : '0,240,255'}, 0.25)`,
                boxShadow: `inset 0 0 10px rgba(${tool.permission === 'HIGH' ? '255,0,85' : tool.permission === 'MEDIUM' ? '157,0,255' : '0,240,255'}, 0.1)`,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                background: 'rgba(5, 10, 20, 0.4)',
                cursor: 'pointer',
                transition: 'all 0.3s'
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.borderColor = tool.color;
                e.currentTarget.style.boxShadow = `0 0 15px ${tool.color}, inset 0 0 10px ${tool.color}`;
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.borderColor = `rgba(${tool.permission === 'HIGH' ? '255,0,85' : tool.permission === 'MEDIUM' ? '157,0,255' : '0,240,255'}, 0.25)`;
                e.currentTarget.style.boxShadow = `inset 0 0 10px rgba(${tool.permission === 'HIGH' ? '255,0,85' : tool.permission === 'MEDIUM' ? '157,0,255' : '0,240,255'}, 0.1)`;
              }}
            >
              {/* Concentric dash rotation border */}
              <svg 
                width="54" 
                height="54" 
                style={{ 
                  position: 'absolute', 
                  animation: 'spin-clockwise 10s linear infinite', 
                  pointerEvents: 'none' 
                }}
              >
                <circle cx="27" cy="27" r="23" fill="none" stroke={tool.color} strokeWidth="1" strokeDasharray="4 8" opacity="0.4" />
              </svg>
              
              <div style={{ color: tool.color, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                {tool.icon}
              </div>
            </div>

            <span 
              style={{ 
                fontFamily: 'var(--font-mono)', 
                fontSize: '0.55rem', 
                fontWeight: 'bold', 
                color: '#fff',
                letterSpacing: '0.5px' 
              }}
            >
              {tool.short}
            </span>
          </div>
        ))}
      </div>

      <div style={{ display: 'flex', alignItems: 'center', gap: '6px', marginTop: 'auto', borderTop: '1px solid rgba(0, 240, 255, 0.08)', paddingTop: '10px' }}>
        <Shield size={10} style={{ color: 'var(--success)' }} />
        <span style={{ fontSize: '0.55rem', color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>
          SECURE_POLICIES: AUTO_ENFORCE
        </span>
      </div>
    </div>
  );
}
