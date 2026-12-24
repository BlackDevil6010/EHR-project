import React, { useEffect, useMemo, useRef, useState } from 'react';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import {
  MapPin, Navigation, PhoneCall, AlertTriangle, Building2,
  Pill, ShieldCheck, Clock, Compass, Search, ExternalLink
} from 'lucide-react';

// Sample demo hospital & medical shop directory (relative offsets around the active reference city,
// plus real Chennai coordinates for default demo). Clearly labeled as sample demo data.
const DEMO_CITIES = [
  { name: 'Chennai, IN', lat: 13.0827, lng: 80.2707 },
  { name: 'Bengaluru, IN', lat: 12.9716, lng: 77.5946 },
  { name: 'Mumbai, IN', lat: 19.0760, lng: 72.8777 },
  { name: 'New Delhi, IN', lat: 28.6139, lng: 77.2090 },
];

function buildSampleHospitals(centerLat, centerLng) {
  return [
    {
      id: 'hosp-1',
      name: 'Apollo Heart & Multi-Specialty Center',
      specialties: ['Cardiology', 'Emergency', 'Internal Medicine'],
      onMediLink: true,
      emergency24x7: true,
      phone: '+91-44-2829-3333',
      lat: centerLat + 0.014,
      lng: centerLng + 0.018,
    },
    {
      id: 'hosp-2',
      name: 'MIOT Clinical & Pulmonary Institute',
      specialties: ['Pulmonology', 'Oncology', 'Nephrology', 'Emergency'],
      onMediLink: true,
      emergency24x7: true,
      phone: '+91-44-4200-2288',
      lat: centerLat - 0.021,
      lng: centerLng + 0.011,
    },
    {
      id: 'hosp-3',
      name: 'Metro Diabetes & Endocrine Clinic',
      specialties: ['Endocrinology', 'General Medicine'],
      onMediLink: true,
      emergency24x7: false,
      phone: '+91-44-2434-1100',
      lat: centerLat + 0.008,
      lng: centerLng - 0.012,
    },
    {
      id: 'hosp-4',
      name: 'City General Trauma & Emergency Hospital',
      specialties: ['Emergency', 'Cardiology', 'General Medicine', 'Nephrology'],
      onMediLink: false,
      emergency24x7: true,
      phone: '+91-44-2530-5000',
      lat: centerLat - 0.009,
      lng: centerLng - 0.016,
    },
    {
      id: 'hosp-5',
      name: 'Sunrise Oncology & Renal Care',
      specialties: ['Oncology', 'Nephrology'],
      onMediLink: true,
      emergency24x7: false,
      phone: '+91-44-2615-9900',
      lat: centerLat + 0.027,
      lng: centerLng - 0.022,
    },
  ];
}

function buildSampleShops(centerLat, centerLng) {
  return [
    {
      id: 'shop-1',
      name: 'MedPlus 24x7 Pharmacy',
      hours: 'Open 24 Hours',
      lat: centerLat + 0.005,
      lng: centerLng + 0.006,
    },
    {
      id: 'shop-2',
      name: 'Apollo Pharmacy Express',
      hours: '07:00 AM – 11:00 PM',
      lat: centerLat - 0.007,
      lng: centerLng + 0.009,
    },
    {
      id: 'shop-3',
      name: 'Jan Aushadhi Kendra Medicals',
      hours: '08:30 AM – 09:30 PM',
      lat: centerLat + 0.011,
      lng: centerLng - 0.008,
    },
    {
      id: 'shop-4',
      name: 'CareFirst Neighborhood Chemists',
      hours: '08:00 AM – 10:30 PM',
      lat: centerLat - 0.012,
      lng: centerLng - 0.005,
    },
  ];
}

function haversineKm(lat1, lon1, lat2, lon2) {
  const R = 6371;
  const toRad = (d) => (d * Math.PI) / 180;
  const dLat = toRad(lat2 - lat1);
  const dLon = toRad(lon2 - lon1);
  const a =
    Math.sin(dLat / 2) * Math.sin(dLat / 2) +
    Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLon / 2) * Math.sin(dLon / 2);
  return R * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
}

function inferNeededSpecialties(conditions = []) {
  const text = conditions.map((c) => (c.description || '').toLowerCase()).join(' ');
  const needed = new Set();
  if (/heart|cardio|hypertension|bp|coronary|angina|stemi|arrhythmia/.test(text)) needed.add('Cardiology');
  if (/diabet|glucose|hba1c|glycemic|thyroid|endocrin/.test(text)) needed.add('Endocrinology');
  if (/asthma|copd|lung|respirat|pneumonia|bronch/.test(text)) needed.add('Pulmonology');
  if (/cancer|carcinoma|oncology|tumor|melanoma|lymphoma/.test(text)) needed.add('Oncology');
  if (/kidney|renal|ckd|nephro/.test(text)) needed.add('Nephrology');
  return Array.from(needed);
}

export default function NearbyCareLocator({ conditions = [] }) {
  const [userLocation, setUserLocation] = useState({ lat: 13.0827, lng: 80.2707, label: 'Chennai, IN (Demo Default)' });
  const [locationStatus, setLocationStatus] = useState('');
  const [manualQuery, setManualQuery] = useState('');
  const [searchingLocation, setSearchingLocation] = useState(false);
  const [emergencyMode, setEmergencyMode] = useState(false);
  const [osrmRoutes, setOsrmRoutes] = useState({});
  const [selectedId, setSelectedId] = useState(null);

  const mapContainerRef = useRef(null);
  const mapInstanceRef = useRef(null);
  const markersRef = useRef({});

  const neededSpecialties = useMemo(() => inferNeededSpecialties(conditions), [conditions]);
  const hasEmergencyCondition = useMemo(
    () => conditions.some((c) => /chest pain|angina|stemi|infarction|acute/i.test(c.description || '')),
    [conditions]
  );
  const isEmergency = emergencyMode || hasEmergencyCondition;

  const hospitals = useMemo(() => {
    const raw = buildSampleHospitals(userLocation.lat, userLocation.lng);
    return raw
      .map((h) => {
        const distKm = haversineKm(userLocation.lat, userLocation.lng, h.lat, h.lng);
        const matchedSpecs = h.specialties.filter((s) => neededSpecialties.includes(s));
        // Transparent rule-based score
        let score = 0;
        if (matchedSpecs.length > 0) score += 50;
        if (h.onMediLink) score += 20;
        if (h.emergency24x7) score += isEmergency ? 60 : 15;
        score -= distKm * 3;

        const reasons = [];
        if (matchedSpecs.length > 0) reasons.push(matchedSpecs.join(', '));
        else reasons.push(h.specialties[0]);
        reasons.push(`${distKm.toFixed(1)} km`);
        if (h.onMediLink) reasons.push('On MediLink');
        if (h.emergency24x7) reasons.push('24/7 Emergency');

        return { ...h, distKm, matchedSpecs, score, reasons };
      })
      .sort((a, b) => b.score - a.score);
  }, [userLocation, neededSpecialties, isEmergency]);

  const nearestEmergencyHospital = useMemo(() => {
    return [...hospitals].filter((h) => h.emergency24x7).sort((a, b) => a.distKm - b.distKm)[0];
  }, [hospitals]);

  const medicalShops = useMemo(() => {
    return buildSampleShops(userLocation.lat, userLocation.lng)
      .map((s) => ({
        ...s,
        distKm: haversineKm(userLocation.lat, userLocation.lng, s.lat, s.lng),
      }))
      .sort((a, b) => a.distKm - b.distKm);
  }, [userLocation]);

  // Fetch optional OSRM road distance/duration for top 3 hospitals
  useEffect(() => {
    let cancelled = false;
    const fetchOsrm = async () => {
      const next = {};
      for (const h of hospitals.slice(0, 3)) {
        try {
          const url = `https://router.project-osrm.org/route/v1/driving/${userLocation.lng},${userLocation.lat};${h.lng},${h.lat}?overview=false`;
          const res = await fetch(url);
          if (res.ok) {
            const data = await res.json();
            const route = data.routes?.[0];
            if (route) {
              next[h.id] = {
                roadKm: (route.distance / 1000).toFixed(1),
                minutes: Math.max(1, Math.round(route.duration / 60)),
              };
            }
          }
        } catch {
          // Graceful fallback to Haversine only
        }
      }
      if (!cancelled) setOsrmRoutes(next);
    };
    fetchOsrm();
    return () => {
      cancelled = true;
    };
  }, [userLocation, hospitals]);

  // Initialize and update Leaflet map
  useEffect(() => {
    if (!mapContainerRef.current) return;
    if (!mapInstanceRef.current) {
      mapInstanceRef.current = L.map(mapContainerRef.current).setView([userLocation.lat, userLocation.lng], 13);
      L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; OpenStreetMap contributors',
      }).addTo(mapInstanceRef.current);
    } else {
      mapInstanceRef.current.setView([userLocation.lat, userLocation.lng], 13);
    }

    const map = mapInstanceRef.current;
    Object.values(markersRef.current).forEach((m) => map.removeLayer(m));
    markersRef.current = {};

    const userMarker = L.circleMarker([userLocation.lat, userLocation.lng], {
      radius: 9,
      color: '#1d4ed8',
      fillColor: '#3b82f6',
      fillOpacity: 0.9,
      weight: 3,
    })
      .addTo(map)
      .bindPopup(`<strong>Your Reference Location</strong><br/>${userLocation.label}`);
    markersRef.current['user'] = userMarker;

    hospitals.forEach((h) => {
      const m = L.circleMarker([h.lat, h.lng], {
        radius: 8,
        color: h.emergency24x7 ? '#b91c1c' : '#0f766e',
        fillColor: h.emergency24x7 ? '#ef4444' : '#14b8a6',
        fillOpacity: 0.85,
        weight: 2,
      })
        .addTo(map)
        .bindPopup(`<strong>${h.name}</strong><br/>${h.reasons.join(' • ')}`);
      markersRef.current[h.id] = m;
    });

    medicalShops.forEach((s) => {
      const m = L.circleMarker([s.lat, s.lng], {
        radius: 7,
        color: '#047857',
        fillColor: '#10b981',
        fillOpacity: 0.85,
        weight: 2,
      })
        .addTo(map)
        .bindPopup(`<strong>${s.name}</strong><br/>${s.distKm.toFixed(1)} km • ${s.hours}`);
      markersRef.current[s.id] = m;
    });
  }, [userLocation, hospitals, medicalShops]);

  useEffect(() => {
    return () => {
      if (mapInstanceRef.current) {
        mapInstanceRef.current.remove();
        mapInstanceRef.current = null;
      }
    };
  }, []);

  const handleUseBrowserLocation = () => {
    if (!navigator.geolocation) {
      setLocationStatus('Browser geolocation is unavailable. Please select or type a city.');
      return;
    }
    setLocationStatus('Requesting location permission (not stored)...');
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        setUserLocation({
          lat: pos.coords.latitude,
          lng: pos.coords.longitude,
          label: 'Current Browser Location (Session Only)',
        });
        setLocationStatus('Using current browser location for this session only (not saved).');
      },
      () => {
        setLocationStatus('Location permission denied. Using manual location instead.');
      },
      { timeout: 8000 }
    );
  };

  const handleManualSearch = async (e) => {
    e.preventDefault();
    if (!manualQuery.trim()) return;
    setSearchingLocation(true);
    setLocationStatus('');
    try {
      const res = await fetch(
        `https://nominatim.openstreetmap.org/search?format=json&limit=1&q=${encodeURIComponent(manualQuery.trim())}`
      );
      const data = await res.json();
      if (data && data.length > 0) {
        setUserLocation({
          lat: parseFloat(data[0].lat),
          lng: parseFloat(data[0].lon),
          label: data[0].display_name.split(',').slice(0, 2).join(', '),
        });
        setLocationStatus(`Centered on ${data[0].display_name.split(',')[0]} (not stored).`);
      } else {
        setLocationStatus('Location not found. Try a city name like "Chennai" or "Bengaluru".');
      }
    } catch {
      setLocationStatus('Could not reach OpenStreetMap geocoder. Use a quick city button below.');
    } finally {
      setSearchingLocation(false);
    }
  };

  const focusOnMarker = (item) => {
    setSelectedId(item.id);
    if (mapInstanceRef.current && markersRef.current[item.id]) {
      mapInstanceRef.current.setView([item.lat, item.lng], 14);
      markersRef.current[item.id].openPopup();
    }
  };

  const directionsUrl = (lat, lng) =>
    `https://www.openstreetmap.org/directions?engine=fossgis_osrm_car&route=${userLocation.lat}%2C${userLocation.lng}%3B${lat}%2C${lng}`;

  return (
    <div className="space-y-6">
      {/* Emergency Red-Flag Banner */}
      {isEmergency && nearestEmergencyHospital && (
        <div className="rounded-2xl p-5 bg-red-600 text-white shadow-lg flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div className="flex items-start gap-3">
            <AlertTriangle className="w-7 h-7 flex-shrink-0 mt-0.5" />
            <div>
              <h3 className="text-lg font-extrabold">Emergency Care Guidance — Call 108 Ambulance</h3>
              <p className="text-sm text-red-100">
                Nearest 24/7 Emergency Hospital: <strong>{nearestEmergencyHospital.name}</strong> ({nearestEmergencyHospital.distKm.toFixed(1)} km away)
              </p>
            </div>
          </div>
          <div className="flex flex-wrap gap-2">
            <a
              href="tel:108"
              className="inline-flex items-center gap-2 px-4 py-2 bg-white text-red-700 font-extrabold text-sm rounded-xl shadow hover:bg-red-50"
            >
              <PhoneCall className="w-4 h-4" /> Call 108
            </a>
            <a
              href={directionsUrl(nearestEmergencyHospital.lat, nearestEmergencyHospital.lng)}
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center gap-2 px-4 py-2 bg-red-800 text-white font-bold text-sm rounded-xl hover:bg-red-900"
            >
              <Navigation className="w-4 h-4" /> Directions
            </a>
          </div>
        </div>
      )}

      {/* Location Controls */}
      <div className="glass-card p-5 space-y-4">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
          <div>
            <h2 className="text-xl font-extrabold text-slate-800 flex items-center gap-2">
              <Compass className="w-5 h-5 text-primary-600" />
              Suggested Hospitals & Nearby Medical Shops
            </h2>
            <p className="text-xs text-slate-500 mt-0.5">
              Ranked transparently by specialty match, distance, MediLink record-sharing availability, and 24/7 emergency care. Your location is never stored.
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              onClick={handleUseBrowserLocation}
              className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl text-xs font-bold bg-primary-600 text-white hover:bg-primary-700"
            >
              <MapPin className="w-4 h-4" /> Use My Location
            </button>
            <button
              type="button"
              onClick={() => setEmergencyMode((v) => !v)}
              className={`inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl text-xs font-bold border transition-colors ${
                emergencyMode
                  ? 'bg-red-600 text-white border-red-600'
                  : 'bg-red-50 text-red-700 border-red-200 hover:bg-red-100'
              }`}
            >
              <AlertTriangle className="w-4 h-4" />
              {emergencyMode ? 'Emergency Mode ON' : 'Chest Pain / Emergency'}
            </button>
          </div>
        </div>

        <div className="flex flex-col md:flex-row gap-3 items-stretch md:items-center">
          <form onSubmit={handleManualSearch} className="flex-1 flex gap-2">
            <div className="relative flex-1">
              <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                value={manualQuery}
                onChange={(e) => setManualQuery(e.target.value)}
                placeholder="Or type your city / area (e.g., Adyar, Chennai)..."
                className="w-full pl-9 pr-3 py-2 text-sm border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500"
              />
            </div>
            <button
              type="submit"
              disabled={searchingLocation}
              className="px-4 py-2 text-xs font-bold bg-slate-800 text-white rounded-xl hover:bg-slate-900 disabled:opacity-50"
            >
              {searchingLocation ? 'Finding...' : 'Set Area'}
            </button>
          </form>

          <div className="flex flex-wrap gap-1.5">
            {DEMO_CITIES.map((city) => (
              <button
                key={city.name}
                type="button"
                onClick={() => {
                  setUserLocation({ lat: city.lat, lng: city.lng, label: `${city.name} (Demo)` });
                  setLocationStatus(`Centered on ${city.name} (session only).`);
                }}
                className="px-2.5 py-1.5 text-xs font-semibold bg-slate-100 hover:bg-slate-200 text-slate-700 rounded-lg"
              >
                {city.name}
              </button>
            ))}
          </div>
        </div>

        {locationStatus && (
          <p className="text-xs font-medium text-primary-700 bg-primary-50 px-3 py-1.5 rounded-lg inline-block">
            {locationStatus}
          </p>
        )}

        {neededSpecialties.length > 0 && (
          <div className="text-xs text-slate-600">
            Matched to your recorded conditions:{' '}
            {neededSpecialties.map((s) => (
              <span key={s} className="inline-block ml-1 px-2 py-0.5 rounded-full bg-teal-100 text-teal-800 font-bold">
                {s}
              </span>
            ))}
          </div>
        )}
      </div>

      {/* OpenStreetMap Leaflet View */}
      <div className="glass-card p-3 overflow-hidden">
        <div ref={mapContainerRef} className="w-full h-80 rounded-xl z-0" />
        <div className="flex flex-wrap items-center justify-between gap-2 px-2 pt-2 text-[11px] text-slate-500">
          <span>Map data &copy; OpenStreetMap • Sample demo hospital & pharmacy directory (not exhaustive).</span>
          <div className="flex items-center gap-3">
            <span className="flex items-center gap-1"><span className="w-2.5 h-2.5 rounded-full bg-blue-500 inline-block" /> You</span>
            <span className="flex items-center gap-1"><span className="w-2.5 h-2.5 rounded-full bg-red-500 inline-block" /> 24/7 Emergency</span>
            <span className="flex items-center gap-1"><span className="w-2.5 h-2.5 rounded-full bg-teal-500 inline-block" /> MediLink Hospital</span>
            <span className="flex items-center gap-1"><span className="w-2.5 h-2.5 rounded-full bg-emerald-500 inline-block" /> Medical Shop</span>
          </div>
        </div>
      </div>

      {/* Suggested Hospitals & Nearby Medical Shops */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="glass-card p-5 space-y-3">
          <h3 className="text-base font-extrabold text-slate-800 flex items-center gap-2">
            <Building2 className="w-5 h-5 text-primary-600" />
            Suggested Hospitals ({hospitals.length})
          </h3>
          <div className="space-y-3">
            {hospitals.map((h) => {
              const route = osrmRoutes[h.id];
              return (
                <div
                  key={h.id}
                  onClick={() => focusOnMarker(h)}
                  className={`p-4 rounded-xl border cursor-pointer transition-all ${
                    selectedId === h.id
                      ? 'border-primary-500 bg-primary-50/40 shadow-sm'
                      : 'border-slate-200 bg-white/70 hover:border-primary-300'
                  }`}
                >
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <h4 className="font-bold text-slate-900 text-sm">{h.name}</h4>
                      <div className="flex flex-wrap gap-1.5 mt-1.5">
                        {h.reasons.map((r, idx) => (
                          <span
                            key={idx}
                            className={`text-[11px] font-semibold px-2 py-0.5 rounded-full ${
                              r === 'On MediLink'
                                ? 'bg-indigo-100 text-indigo-800'
                                : r === '24/7 Emergency'
                                ? 'bg-red-100 text-red-700'
                                : 'bg-slate-100 text-slate-700'
                            }`}
                          >
                            {r}
                          </span>
                        ))}
                      </div>
                      {route && (
                        <p className="text-[11px] text-slate-500 mt-1.5">
                          Road route: ~{route.roadKm} km ({route.minutes} min drive)
                        </p>
                      )}
                    </div>
                    <a
                      href={directionsUrl(h.lat, h.lng)}
                      target="_blank"
                      rel="noreferrer"
                      onClick={(e) => e.stopPropagation()}
                      className="inline-flex items-center gap-1 px-2.5 py-1.5 text-xs font-bold bg-primary-600 text-white rounded-lg hover:bg-primary-700 flex-shrink-0"
                    >
                      <Navigation className="w-3.5 h-3.5" /> Directions
                    </a>
                  </div>
                  {h.onMediLink && (
                    <p className="text-[11px] text-indigo-700 font-medium mt-2 flex items-center gap-1">
                      <ShieldCheck className="w-3.5 h-3.5" /> Supports consent-based MediLink FHIR record sharing
                    </p>
                  )}
                </div>
              );
            })}
          </div>
        </div>

        <div className="glass-card p-5 space-y-3">
          <h3 className="text-base font-extrabold text-slate-800 flex items-center gap-2">
            <Pill className="w-5 h-5 text-emerald-600" />
            Nearby Medical Shops ({medicalShops.length})
          </h3>
          <div className="space-y-3">
            {medicalShops.map((s) => (
              <div
                key={s.id}
                onClick={() => focusOnMarker(s)}
                className={`p-4 rounded-xl border cursor-pointer transition-all ${
                  selectedId === s.id
                    ? 'border-emerald-500 bg-emerald-50/40 shadow-sm'
                    : 'border-slate-200 bg-white/70 hover:border-emerald-300'
                }`}
              >
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <h4 className="font-bold text-slate-900 text-sm">{s.name}</h4>
                    <div className="flex flex-wrap items-center gap-2 mt-1.5 text-xs text-slate-600">
                      <span className="font-semibold text-emerald-700">{s.distKm.toFixed(1)} km away</span>
                      <span>•</span>
                      <span className="inline-flex items-center gap-1"><Clock className="w-3.5 h-3.5" /> {s.hours}</span>
                    </div>
                  </div>
                  <a
                    href={directionsUrl(s.lat, s.lng)}
                    target="_blank"
                    rel="noreferrer"
                    onClick={(e) => e.stopPropagation()}
                    className="inline-flex items-center gap-1 px-2.5 py-1.5 text-xs font-bold bg-emerald-600 text-white rounded-lg hover:bg-emerald-700 flex-shrink-0"
                  >
                    <ExternalLink className="w-3.5 h-3.5" /> Get Directions
                  </a>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
