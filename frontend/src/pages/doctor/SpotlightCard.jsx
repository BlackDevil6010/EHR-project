import React, { useRef, useState, useEffect } from 'react';
import './SpotlightCard.css';

function hexToRgba(hex, alpha = 1) {
  if (!hex) return `rgba(255, 255, 255, ${alpha})`;
  let c = hex.replace('#', '').trim();
  if (c.length === 3) {
    c = c.split('').map((ch) => ch + ch).join('');
  }
  const num = parseInt(c, 16);
  if (Number.isNaN(num)) return `rgba(255, 255, 255, ${alpha})`;
  const r = (num >> 16) & 255;
  const g = (num >> 8) & 255;
  const b = num & 255;
  return `rgba(${r}, ${g}, ${b}, ${alpha})`;
}

export default function SpotlightCard({
  children,
  theme = 'dark',
  spotlightColor = '#ffffff',
  intensity = 0.15,
  spotlightSize = 240,
  softness = 0.7,
  shape = 'circle',
  borderGlow = 0.6,
  proximity = 80,
  smoothing = 0.3,
  grain = 0,
  ambient = false,
  flare = false,
  className = '',
  style = {},
}) {
  const cardRef = useRef(null);
  const targetPos = useRef({ x: 0, y: 0 });
  const currentPos = useRef({ x: 0, y: 0 });
  const rafRef = useRef(null);

  const [pos, setPos] = useState({ x: 0, y: 0 });
  const [opacity, setOpacity] = useState(0);
  const [borderOpacity, setBorderOpacity] = useState(0);

  useEffect(() => {
    let mounted = true;
    const lerpFactor = Math.max(0.08, Math.min(1, 1 - smoothing * 0.75));

    const animate = () => {
      if (!mounted) return;
      const dx = targetPos.current.x - currentPos.current.x;
      const dy = targetPos.current.y - currentPos.current.y;

      if (Math.abs(dx) > 0.2 || Math.abs(dy) > 0.2) {
        currentPos.current.x += dx * lerpFactor;
        currentPos.current.y += dy * lerpFactor;
        setPos({ x: currentPos.current.x, y: currentPos.current.y });
      }
      rafRef.current = requestAnimationFrame(animate);
    };

    rafRef.current = requestAnimationFrame(animate);
    return () => {
      mounted = false;
      if (rafRef.current) cancelAnimationFrame(rafRef.current);
    };
  }, [smoothing]);

  useEffect(() => {
    if (!proximity || proximity <= 0) return;

    const handleGlobalMouseMove = (e) => {
      const el = cardRef.current;
      if (!el) return;
      const rect = el.getBoundingClientRect();
      const x = e.clientX - rect.left;
      const y = e.clientY - rect.top;

      targetPos.current = { x, y };

      const distX = Math.max(rect.left - e.clientX, 0, e.clientX - rect.right);
      const distY = Math.max(rect.top - e.clientY, 0, e.clientY - rect.bottom);
      const distance = Math.hypot(distX, distY);

      if (distance === 0) {
        setOpacity(1);
        setBorderOpacity(1);
      } else if (distance < proximity) {
        const proxFactor = 1 - distance / proximity;
        setOpacity(proxFactor * 0.45);
        setBorderOpacity(proxFactor * 0.85);
      } else {
        setOpacity(0);
        setBorderOpacity(0);
      }
    };

    window.addEventListener('mousemove', handleGlobalMouseMove, { passive: true });
    return () => window.removeEventListener('mousemove', handleGlobalMouseMove);
  }, [proximity]);

  const handleMouseMove = (e) => {
    if (!cardRef.current) return;
    const rect = cardRef.current.getBoundingClientRect();
    targetPos.current = {
      x: e.clientX - rect.left,
      y: e.clientY - rect.top,
    };
    setOpacity(1);
    setBorderOpacity(1);
  };

  const handleMouseEnter = (e) => {
    if (!cardRef.current) return;
    const rect = cardRef.current.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;
    targetPos.current = { x, y };
    currentPos.current = { x, y };
    setPos({ x, y });
    setOpacity(1);
    setBorderOpacity(1);
  };

  const handleMouseLeave = () => {
    if (!proximity || proximity <= 0) {
      setOpacity(0);
      setBorderOpacity(0);
    }
  };

  const stopPct = Math.round(Math.max(40, Math.min(100, softness * 100)));
  const radialShape = shape === 'ellipse' ? 'ellipse' : 'circle';
  const primaryColor = hexToRgba(spotlightColor, intensity);
  const midColor = hexToRgba(spotlightColor, intensity * 0.45);
  const borderColor = hexToRgba(spotlightColor, borderGlow);

  return (
    <div
      ref={cardRef}
      onMouseMove={handleMouseMove}
      onMouseEnter={handleMouseEnter}
      onMouseLeave={handleMouseLeave}
      className={`spotlight-card spotlight-card--${theme} group ${className}`}
      style={style}
    >
      {ambient && <div className="spotlight-card__ambient" />}

      {/* Main Cursor Spotlight */}
      <div
        className="spotlight-card__spotlight"
        style={{
          opacity,
          background: `radial-gradient(${radialShape} ${spotlightSize}px at ${pos.x}px ${pos.y}px, ${primaryColor} 0%, ${midColor} ${ Math.round(stopPct * 0.5) }%, transparent ${stopPct}%)`,
        }}
      />

      {/* Interactive Border Glow */}
      {borderGlow > 0 && (
        <div
          className="spotlight-card__border-glow"
          style={{
            opacity: borderOpacity,
            background: `radial-gradient(${radialShape} ${Math.round(spotlightSize * 0.95)}px at ${pos.x}px ${pos.y}px, ${borderColor} 0%, rgba(56, 189, 248, ${borderGlow * 0.5}) 45%, transparent 78%)`,
          }}
        />
      )}

      {/* Flare Specular Highlight */}
      {flare && (
        <div
          className="spotlight-card__flare"
          style={{
            opacity: opacity * 0.85,
            background: `radial-gradient(circle ${Math.round(spotlightSize * 0.42)}px at ${pos.x}px ${pos.y}px, ${hexToRgba(spotlightColor, intensity * 1.4)} 0%, rgba(56, 189, 248, ${intensity * 0.6}) 40%, transparent 75%)`,
          }}
        />
      )}

      {/* Optional Grain */}
      {grain > 0 && (
        <div
          className="spotlight-card__grain"
          style={{ opacity: Math.min(1, grain) }}
        />
      )}

      {/* Card Inner Content */}
      <div className="spotlight-card__content">
        {children}
      </div>
    </div>
  );
}
