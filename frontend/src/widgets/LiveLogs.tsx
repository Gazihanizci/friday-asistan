import { useEffect, useRef } from 'react';
import { useStore } from '../store/useStore';
import { Terminal } from 'lucide-react';

export default function LiveLogs() {
  const { logs } = useStore();
  const terminalEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    terminalEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [logs]);

  return (
    <div
      style={{
        display: 'flex',
        flexDirection: 'column',
        height: '100%',
        fontFamily: 'var(--font-mono)',
        fontSize: '0.8rem',
      }}
    >
      {/* Console log list */}
      <div
        style={{
          flexGrow: 1,
          overflowY: 'auto',
          display: 'flex',
          flexDirection: 'column',
          gap: '6px',
          paddingRight: '6px',
        }}
      >
        {logs.length === 0 ? (
          <div style={{ color: 'var(--text-muted)', fontStyle: 'italic', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Terminal size={14} className="hud-blinker" />
            <span>Kanal dinleniyor... Komutlar veya sistem durumu değiştikçe log akışı başlayacaktır.</span>
          </div>
        ) : (
          logs.map((log, idx) => {
            let color = 'rgba(165, 243, 252, 0.9)'; // Default info cyan-white
            let prefix = '●';
            
            if (log.includes('[WARNING]')) {
              color = 'var(--warning)';
              prefix = '▲';
            } else if (log.includes('[ERROR]') || log.includes('[CRITICAL]')) {
              color = 'var(--danger)';
              prefix = '✖';
            } else if (log.includes('[Sistem]')) {
              color = '#d8b4fe'; // Purple system
              prefix = '◆';
            } else if (log.includes('[Komut Gönderildi]')) {
              color = 'var(--success)';
              prefix = '»';
            }

            return (
              <div 
                key={idx} 
                style={{ 
                  color: color,
                  lineHeight: '1.4',
                  whiteSpace: 'pre-wrap',
                  display: 'flex',
                  alignItems: 'flex-start',
                  gap: '8px',
                  borderLeft: `2px solid ${color === 'var(--success)' ? 'var(--success)' : 'transparent'}`,
                  paddingLeft: '4px'
                }}
              >
                <span style={{ opacity: 0.6, flexShrink: 0 }}>{prefix}</span>
                <span>{log}</span>
              </div>
            );
          })
        )}
        <div ref={terminalEndRef} />
      </div>
    </div>
  );
}
