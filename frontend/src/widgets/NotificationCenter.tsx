import { Mail, CloudSun, BellRing, User } from 'lucide-react';

export default function NotificationCenter() {
  const weather = {
    temp: 22,
    city: 'IST',
    condition: 'PART_CLOUD',
    wind: 14
  };

  const emails = [
    { from: 'TS', subject: 'Mark 85', time: '14:28' },
    { from: 'BB', subject: 'Gamma Ray', time: '11:05' }
  ];

  const reminders = [
    { title: 'MEET', time: '10m', type: 'warn' },
    { title: 'BACKUP', time: '02:00', type: 'info' }
  ];

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '14px', height: '100%' }}>
      {/* 1. Circular Weather Dashboard */}
      <div 
        style={{ 
          display: 'flex',
          justifyContent: 'space-around',
          alignItems: 'center',
          padding: '10px 4px', 
          border: '1px solid rgba(0, 240, 255, 0.08)', 
          borderRadius: '12px', 
          background: 'rgba(0, 0, 0, 0.25)',
        }}
      >
        {/* Main Temperature Circle */}
        <div style={{ position: 'relative', width: '70px', height: '70px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          <svg width="70" height="70" style={{ transform: 'rotate(-90deg)', position: 'absolute' }}>
            <circle cx="35" cy="35" r="28" fill="none" stroke="rgba(255,255,255,0.03)" strokeWidth="3" />
            <circle 
              cx="35" 
              cy="35" 
              r="28" 
              fill="none" 
              stroke="var(--primary)" 
              strokeWidth="4" 
              strokeDasharray="175"
              strokeDashoffset="45"
              strokeLinecap="round"
            />
          </svg>
          <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', fontFamily: 'var(--font-mono)' }}>
            <span style={{ fontSize: '1.1rem', fontWeight: 800, color: '#fff', textShadow: '0 0 8px rgba(0, 240, 255, 0.5)' }}>{weather.temp}°</span>
            <span style={{ fontSize: '0.55rem', color: 'var(--text-muted)', marginTop: '-2px' }}>{weather.city}</span>
          </div>
        </div>

        {/* Secondary Weather metrics as mini rings */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <div style={{ width: '22px', height: '22px', borderRadius: '50%', border: '1px solid var(--primary)', display: 'flex', alignItems: 'center', justifyContent: 'center', background: 'rgba(0,240,255,0.05)' }}>
              <CloudSun size={10} style={{ color: 'var(--primary)' }} />
            </div>
            <span style={{ fontSize: '0.55rem', fontFamily: 'var(--font-mono)', color: '#fff' }}>{weather.condition}</span>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <div style={{ width: '22px', height: '22px', borderRadius: '50%', border: '1px solid var(--secondary)', display: 'flex', alignItems: 'center', justifyContent: 'center', background: 'rgba(157,0,255,0.05)' }}>
              <span style={{ fontSize: '0.55rem', fontFamily: 'var(--font-mono)', color: 'var(--secondary)', fontWeight: 'bold' }}>W</span>
            </div>
            <span style={{ fontSize: '0.55rem', fontFamily: 'var(--font-mono)', color: '#fff' }}>{weather.wind} km/h</span>
          </div>
        </div>
      </div>

      {/* 2. Notification Ring List (Emails) */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
        <span style={{ fontSize: '0.65rem', fontFamily: 'var(--font-mono)', letterSpacing: '1px', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '6px' }}>
          <Mail size={11} style={{ color: 'var(--primary)' }} />
          INTEL_FEED
        </span>
        <div style={{ display: 'flex', justifyContent: 'space-around', gap: '8px', paddingTop: '4px' }}>
          {emails.map((email, idx) => (
            <div 
              key={idx} 
              title={`${email.from}: ${email.subject} (${email.time})`}
              style={{ 
                display: 'flex', 
                flexDirection: 'column', 
                alignItems: 'center',
                gap: '4px',
                width: '45%'
              }}
            >
              <div 
                style={{ 
                  width: '38px', 
                  height: '38px', 
                  borderRadius: '50%', 
                  border: '1.5px solid rgba(0, 240, 255, 0.2)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  background: 'rgba(255, 255, 255, 0.02)',
                  cursor: 'pointer',
                  position: 'relative'
                }}
              >
                {/* Micro spinning indicator for active notification */}
                <svg width="38" height="38" style={{ position: 'absolute', animation: 'spin-clockwise 8s linear infinite' }}>
                  <circle cx="19" cy="19" r="16" fill="none" stroke="var(--primary)" strokeWidth="1" strokeDasharray="3 9" opacity="0.5" />
                </svg>
                <User size={12} style={{ color: 'var(--primary)' }} />
              </div>
              <span style={{ fontSize: '0.6rem', color: '#fff', fontWeight: 'bold', fontFamily: 'var(--font-mono)' }}>{email.from}</span>
              <span style={{ fontSize: '0.5rem', color: 'var(--text-muted)', marginTop: '-3px' }}>{email.time}</span>
            </div>
          ))}
        </div>
      </div>

      {/* 3. Alert Status Rings (Reminders) */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '6px', borderTop: '1px solid rgba(0, 240, 255, 0.08)', paddingTop: '10px' }}>
        <span style={{ fontSize: '0.65rem', fontFamily: 'var(--font-mono)', letterSpacing: '1px', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '6px' }}>
          <BellRing size={11} style={{ color: 'var(--secondary)' }} />
          SCHED_ALERTS
        </span>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
          {reminders.map((rem, idx) => (
            <div 
              key={idx} 
              style={{ 
                padding: '6px 12px', 
                border: '1px solid rgba(255, 255, 255, 0.02)', 
                borderRadius: '8px', 
                background: 'rgba(0, 0, 0, 0.1)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                {/* Glowing alert status ring indicator */}
                <div 
                  style={{ 
                    width: '14px', 
                    height: '14px', 
                    borderRadius: '50%', 
                    border: `1.5px solid ${rem.type === 'warn' ? 'var(--accent)' : 'var(--primary)'}`,
                    boxShadow: `0 0 6px ${rem.type === 'warn' ? 'var(--accent-glow)' : 'var(--primary-glow)'}`,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    background: 'transparent'
                  }}
                >
                  <div style={{ width: '4px', height: '4px', borderRadius: '50%', background: rem.type === 'warn' ? 'var(--accent)' : 'var(--primary)' }} />
                </div>
                <span style={{ color: '#fff', fontSize: '0.65rem', fontWeight: 'bold', fontFamily: 'var(--font-mono)' }}>{rem.title}</span>
              </div>
              <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.6rem', color: 'var(--text-muted)' }}>
                {rem.time}
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
