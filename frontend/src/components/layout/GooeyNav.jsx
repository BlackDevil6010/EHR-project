import React, { useRef, useEffect, useState } from 'react';
import './GooeyNav.css';

export default function GooeyNav({
  items = [],
  initialActiveIndex = 0,
  theme = 'dark',
  size = 'md',
  frame = true,
  particleCount = 15,
  spread = 56,
  animationTime = 600,
  timeVariance = 300,
  gooeyness = 0.5,
  wobble = 0.5,
  hoverEffect = true,
  onChange
}) {
  const containerRef = useRef(null);
  const navRef = useRef(null);
  const filterRef = useRef(null);
  const [activeIndex, setActiveIndex] = useState(initialActiveIndex);

  useEffect(() => {
    setActiveIndex(initialActiveIndex);
  }, [initialActiveIndex]);

  const noise = (n = 1) => n / 2 - Math.random() * n;

  const getXY = (distance, pointIndex, totalPoints) => {
    const angle = ((360 + noise(8)) / totalPoints) * pointIndex * (Math.PI / 180);
    return [distance * Math.cos(angle), distance * Math.sin(angle)];
  };

  const createParticle = (i, t, d, r) => {
    const rotate = noise(r / 10);
    const violetPalette = ['#8814ff', '#7400ff', '#a855f7', '#c084fc'];
    return {
      start: getXY(d[0], particleCount - i, particleCount),
      end: getXY(d[1] + noise(7), particleCount - i, particleCount),
      time: t,
      scale: 1 + noise(0.25),
      color: violetPalette[i % violetPalette.length],
      rotate: rotate > 0 ? (rotate + r / 20) * 10 : (rotate - r / 20) * 10
    };
  };

  const makeParticles = (element) => {
    if (!element) return;
    const d = [Math.max(20, spread * 0.65), spread];
    const r = 100;
    const bubbleTime = animationTime * 2 + timeVariance;
    element.style.setProperty('--time', `${bubbleTime}ms`);

    for (let i = 0; i < particleCount; i++) {
      const t = animationTime * 2 + noise(timeVariance * 2);
      const p = createParticle(i, t, d, r);
      element.classList.remove('active');

      setTimeout(() => {
        const particle = document.createElement('span');
        const point = document.createElement('span');
        particle.classList.add('particle');
        particle.style.setProperty('--start-x', `${p.start[0]}px`);
        particle.style.setProperty('--start-y', `${p.start[1]}px`);
        particle.style.setProperty('--end-x', `${p.end[0]}px`);
        particle.style.setProperty('--end-y', `${p.end[1]}px`);
        particle.style.setProperty('--time', `${p.time}ms`);
        particle.style.setProperty('--scale', `${p.scale}`);
        particle.style.setProperty('--color', p.color);
        particle.style.setProperty('--rotate', `${p.rotate}deg`);

        point.classList.add('point');
        particle.appendChild(point);
        element.appendChild(particle);

        requestAnimationFrame(() => {
          element.classList.add('active');
        });

        setTimeout(() => {
          try {
            element.removeChild(particle);
          } catch {
            // ignore if already removed
          }
        }, t);
      }, 20);
    }
  };

  const updateEffectPosition = (element) => {
    if (!containerRef.current || !filterRef.current || !element) return;
    const containerRect = containerRef.current.getBoundingClientRect();
    const pos = element.getBoundingClientRect();

    const styles = {
      left: `${pos.x - containerRect.x}px`,
      top: `${pos.y - containerRect.y}px`,
      width: `${pos.width}px`,
      height: `${pos.height}px`
    };
    Object.assign(filterRef.current.style, styles);
  };

  const handleClick = (e, index, item) => {
    e.preventDefault();
    setActiveIndex(index);
    if (filterRef.current) {
      const particles = filterRef.current.querySelectorAll('.particle');
      particles.forEach((p) => {
        try {
          filterRef.current.removeChild(p);
        } catch {}
      });
      makeParticles(filterRef.current);
    }
    if (onChange) {
      onChange(index, item);
    }
  };

  useEffect(() => {
    if (!navRef.current || !containerRef.current) return;
    const syncPosition = () => {
      const activeLi = navRef.current?.querySelectorAll('li')[activeIndex];
      if (activeLi) {
        updateEffectPosition(activeLi);
        filterRef.current?.classList.add('active');
      }
    };

    syncPosition();
    const t1 = setTimeout(syncPosition, 60);
    const t2 = setTimeout(syncPosition, 200);
    const t3 = setTimeout(syncPosition, 400);

    const resizeObserver = new ResizeObserver(syncPosition);
    resizeObserver.observe(containerRef.current);
    navRef.current.querySelectorAll('li').forEach((li) => resizeObserver.observe(li));

    return () => {
      clearTimeout(t1);
      clearTimeout(t2);
      clearTimeout(t3);
      resizeObserver.disconnect();
    };
  }, [activeIndex, items.length]);

  const wobbleDuration = `${Math.max(0.25, wobble * 0.8).toFixed(2)}s`;

  return (
    <div
      ref={containerRef}
      style={{ '--wobble-duration': wobbleDuration }}
      className={[
        'gooey-nav-container',
        `gooey-theme-${theme}`,
        `gooey-size-${size}`,
        frame ? 'gooey-frame' : '',
        hoverEffect ? 'gooey-hover' : ''
      ]
        .filter(Boolean)
        .join(' ')}
    >
      <nav ref={navRef}>
        <ul>
          {items.map((item, index) => {
            const Icon = item.icon;
            return (
              <li key={item.label || index} className={activeIndex === index ? 'active' : ''}>
                <a
                  href={item.href || '#'}
                  onClick={(e) => handleClick(e, index, item)}
                  title={item.label}
                >
                  {Icon && <Icon className="gooey-nav-icon" />}
                  <span className="gooey-nav-label">{item.label}</span>
                </a>
              </li>
            );
          })}
        </ul>
      </nav>
      <span className="effect" ref={filterRef} />
    </div>
  );
}
