import React, { useState, useEffect } from 'react';
import { Outlet, Link, useLocation, useNavigate } from 'react-router-dom';
import { 
  Activity, Home, Search, BarChart3,
  LogOut, Bell, User
} from 'lucide-react';
import GooeyNav from './GooeyNav';

export default function MainLayout({ role }) {
  const location = useLocation();
  const navigate = useNavigate();
  
  const userStr = localStorage.getItem('user');
  const user = userStr ? JSON.parse(userStr) : null;
  const userName = user?.name || (role === 'patient' ? 'Patient' : 'Doctor');
  const initials = userName.split(' ').map(n => n[0]).join('').substring(0, 2).toUpperCase();

  const [notifications, setNotifications] = useState([]);
  const [showNotifications, setShowNotifications] = useState(false);
  const safeNotifications = Array.isArray(notifications) ? notifications : [];
  const unreadCount = safeNotifications.filter(n => !n.is_read).length;

  useEffect(() => {
    const fetchNotifications = async () => {
      try {
        const accessToken = localStorage.getItem('accessToken');
        if (accessToken) {
          const res = await fetch('http://localhost:8000/api/notifications/', {
            headers: { 'Authorization': `Bearer ${accessToken}` }
          });
          if (res.ok) {
            const data = await res.json();
            if (Array.isArray(data)) {
              setNotifications(data);
            }
          }
        }
      } catch (err) {
        console.error(err);
      }
    };
    fetchNotifications();
    const interval = setInterval(fetchNotifications, 10000);
    return () => clearInterval(interval);
  }, []);

  const markAllRead = async () => {
    try {
      const accessToken = localStorage.getItem('accessToken');
      await fetch('http://localhost:8000/api/notifications/mark_all_read/', {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${accessToken}` }
      });
      setNotifications(safeNotifications.map(n => ({...n, is_read: true})));
    } catch(err) {}
  };

  const markRead = async (id) => {
    try {
      const accessToken = localStorage.getItem('accessToken');
      await fetch(`http://localhost:8000/api/notifications/${id}/mark_read/`, {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${accessToken}` }
      });
      setNotifications(safeNotifications.map(n => n.id === id ? {...n, is_read: true} : n));
    } catch(err) {}
  };

  const [pendingConsents, setPendingConsents] = useState([]);
  useEffect(() => {
    if (role === 'patient' && showNotifications) {
      const fetchConsents = async () => {
        try {
          const accessToken = localStorage.getItem('accessToken');
          const res = await fetch('http://localhost:8000/api/consents/', {
            headers: { 'Authorization': `Bearer ${accessToken}` }
          });
          if (res.ok) {
            const data = await res.json();
            if (Array.isArray(data)) {
              setPendingConsents(data.filter(c => c.status === 'pending'));
            }
          }
        } catch (err) {}
      };
      fetchConsents();
    }
  }, [role, showNotifications]);

  const handleAction = async (consentId, action, notificationId) => {
    try {
      const accessToken = localStorage.getItem('accessToken');
      await fetch(`http://localhost:8000/api/consents/${consentId}/${action}/`, {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${accessToken}` }
      });
      // Mark notification as read
      markRead(notificationId);
      // Remove from pending
      setPendingConsents(pendingConsents.filter(c => c.id !== consentId));
    } catch (err) {
      console.error(err);
    }
  };

  const handleLogout = async (e) => {
    e.preventDefault();
    const refreshToken = localStorage.getItem('refreshToken');
    const accessToken = localStorage.getItem('accessToken');
    if (refreshToken && accessToken) {
      try {
        await fetch('http://localhost:8000/api/logout/', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${accessToken}`
          },
          body: JSON.stringify({ refresh: refreshToken })
        });
      } catch (err) {
        console.error('Logout failed:', err);
      }
    }
    localStorage.removeItem('accessToken');
    localStorage.removeItem('refreshToken');
    localStorage.removeItem('user');
    navigate('/login');
  };

  const RefHomeIcon = ({ className = '' }) => (
    <svg className={className} viewBox="0 0 24 24" fill="currentColor" xmlns="http://www.w3.org/2000/svg">
      <path d="M12 3.2L2.5 11.4C2.1 11.75 2.35 12.4 2.88 12.4H5V20C5 20.55 5.45 21 6 21H10V15C10 14.45 10.45 14 11 14H13C13.55 14 14 14.45 14 15V21H18C18.55 21 19 20.55 19 20V12.4H21.12C21.65 12.4 21.9 11.75 21.5 11.4L12 3.2Z" />
    </svg>
  );

  const RefSearchIcon = ({ className = '' }) => (
    <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.6" strokeLinecap="round" strokeLinejoin="round" xmlns="http://www.w3.org/2000/svg">
      <circle cx="11" cy="11" r="7" />
      <line x1="20" y1="20" x2="16.2" y2="16.2" />
    </svg>
  );

  const RefStatsIcon = ({ className = '' }) => (
    <svg className={className} viewBox="0 0 24 24" fill="currentColor" xmlns="http://www.w3.org/2000/svg">
      <path d="M4 3C3.45 3 3 3.45 3 4V20C3 20.55 3.45 21 4 21H20C20.55 21 21 20.55 21 20C21 19.45 20.55 19 20 19H5V4C5 3.45 4.55 3 4 3ZM7.5 10C6.95 10 6.5 10.45 6.5 11V17.5H9.5V11C9.5 10.45 9.05 10 8.5 10H7.5ZM12 6.5C11.45 6.5 11 6.95 11 7.5V17.5H14V7.5C14 6.95 13.55 6.5 13 6.5H12ZM16.5 12.5C15.95 12.5 15.5 12.95 15.5 13.5V17.5H18.5V13.5C18.5 12.95 18.05 12.5 17.5 12.5H16.5Z" />
    </svg>
  );

  const RefProfileIcon = ({ className = '' }) => (
    <svg className={className} viewBox="0 0 24 24" fill="currentColor" xmlns="http://www.w3.org/2000/svg">
      <path d="M12 3.5C9.51 3.5 7.5 5.51 7.5 8C7.5 9.66 8.4 11.11 9.74 11.89C6.42 12.83 4 15.88 4 19.5C4 20.05 4.45 20.5 5 20.5H19C19.55 20.5 20 20.05 20 19.5C20 15.88 17.58 12.83 14.26 11.89C15.6 11.11 16.5 9.66 16.5 8C16.5 5.51 14.49 3.5 12 3.5Z" />
    </svg>
  );

  const doctorNav = [
    { name: 'Home', label: 'Home', path: '/doctor/dashboard', href: '/doctor/dashboard', icon: RefHomeIcon },
    { name: 'Search', label: 'Patients', path: '/doctor/patients', href: '/doctor/patients', icon: RefSearchIcon },
    { name: 'Stats', label: 'Consents', path: '/doctor/consents', href: '/doctor/consents', icon: RefStatsIcon },
    { name: 'Profile', label: 'Profile', path: '/doctor/profile', href: '/doctor/profile', icon: RefProfileIcon },
  ];

  const patientNav = [
    { name: 'Home', label: 'Home', path: '/patient', href: '/patient?tab=records', tab: 'records', icon: RefHomeIcon },
    { name: 'Search', label: 'AI Review', path: '/patient', href: '/patient?tab=ai-review', tab: 'ai-review', icon: RefSearchIcon },
    { name: 'Stats', label: 'Consents', path: '/patient', href: '/patient?tab=consents', tab: 'consents', icon: RefStatsIcon },
    { name: 'Profile', label: 'Profile', path: '/patient/profile', href: '/patient/profile', icon: RefProfileIcon },
  ];

  const navItems = role === 'patient' ? patientNav : doctorNav;

  const getActiveNavIndex = () => {
    if (role === 'patient') {
      if (location.pathname.startsWith('/patient/profile')) return 3;
      const params = new URLSearchParams(location.search);
      const tab = params.get('tab');
      if (tab === 'ai-review') return 1;
      if (tab === 'consents') return 2;
      return 0;
    }
    const idx = navItems.findIndex((item) => location.pathname.startsWith(item.path));
    return idx >= 0 ? idx : 0;
  };

  const activeNavIndex = getActiveNavIndex();

  return (
    <div className="flex flex-col h-screen bg-slate-50 font-sans text-slate-900 overflow-hidden relative">
      {/* Background decorations for depth */}
      <div className="absolute top-0 left-0 w-full h-full overflow-hidden pointer-events-none z-0">
        <div className="absolute top-[-20%] left-[-10%] w-[50%] h-[50%] bg-primary-200/30 rounded-full mix-blend-multiply filter blur-[100px]"></div>
        <div className="absolute bottom-[-20%] right-[-10%] w-[50%] h-[50%] bg-blue-200/30 rounded-full mix-blend-multiply filter blur-[100px]"></div>
      </div>

      {/* Top Horizontal Navigation Bar */}
      <header className="bg-gradient-to-r from-white/95 via-primary-50/70 to-white/95 backdrop-blur-xl border-b border-primary-100/80 shadow-soft z-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 h-20 flex items-center justify-between gap-4">
          {/* Brand */}
          <Link to={role === 'patient' ? '/patient' : '/doctor/dashboard'} className="flex items-center group">
            <div className="p-2 rounded-xl bg-gradient-to-br from-primary-500 to-primary-600 text-white shadow-md shadow-primary-500/25 mr-2.5 group-hover:scale-105 transition-transform">
              <Activity className="h-5 w-5" />
            </div>
            <span className="text-xl font-extrabold bg-clip-text text-transparent bg-gradient-to-r from-slate-800 to-primary-700 tracking-tight">
              MediLink
            </span>
            <span className="ml-2.5 px-2.5 py-0.5 text-[10px] font-bold uppercase tracking-wider rounded-full bg-primary-50 text-primary-700 border border-primary-200 hidden sm:inline-block">
              {role === 'patient' ? 'Patient' : 'Doctor'}
            </span>
          </Link>

          {/* Center Capsule GooeyNav */}
          <div className="hidden md:flex items-center justify-center">
            <GooeyNav
              items={navItems}
              initialActiveIndex={activeNavIndex}
              theme="dark"
              size="md"
              frame
              particleCount={15}
              spread={56}
              animationTime={600}
              timeVariance={300}
              gooeyness={0.5}
              wobble={0.5}
              hoverEffect
              onChange={(index, item) => {
                console.log(index, item.label);
                navigate(item.href);
              }}
            />
          </div>
          
          {/* Right Actions: Notifications, Profile, Sign Out */}
          <div className="flex items-center space-x-3 sm:space-x-4 relative">
            <button onClick={() => setShowNotifications(!showNotifications)} className="p-2 text-slate-400 hover:text-slate-600 relative transition-colors">
              <Bell className="h-5 w-5" />
              {unreadCount > 0 && <span className="absolute top-1.5 right-1.5 h-3 w-3 bg-red-500 rounded-full border-2 border-white text-[8px] flex items-center justify-center text-white font-bold">{unreadCount}</span>}
            </button>
            
            {showNotifications && (
              <div className="absolute top-12 right-12 w-80 bg-white rounded-xl shadow-xl border border-slate-200 overflow-hidden z-50">
                <div className="p-3 border-b border-slate-100 flex justify-between items-center bg-slate-50">
                  <h3 className="font-bold text-slate-800 text-sm">Notifications</h3>
                  {unreadCount > 0 && (
                    <button onClick={markAllRead} className="text-xs text-primary-600 hover:text-primary-800">Mark all read</button>
                  )}
                </div>
                <div className="max-h-80 overflow-y-auto">
                  {safeNotifications.length === 0 ? (
                    <div className="p-4 text-center text-sm text-slate-500">No notifications</div>
                  ) : (
                    safeNotifications.map(n => {
                      // Attempt to match a pending consent to this notification
                      const matchingConsent = pendingConsents.find(c => n.type === 'CONSENT_REQUESTED' && n.message.includes(c.doctor_name));
                      
                      return (
                        <div key={n.id} onClick={() => markRead(n.id)} className={`p-3 border-b border-slate-50 cursor-pointer hover:bg-slate-50 transition-colors ${!n.is_read ? 'bg-primary-50/30' : ''}`}>
                          <div className="flex justify-between items-start mb-1">
                            <span className={`text-xs font-bold ${!n.is_read ? 'text-primary-700' : 'text-slate-600'}`}>{n.type.replace(/_/g, ' ')}</span>
                            <span className="text-[10px] text-slate-400">{new Date(n.created_at).toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}</span>
                          </div>
                          <p className={`text-xs ${!n.is_read ? 'text-slate-800 font-medium' : 'text-slate-500'}`}>{n.message}</p>
                          
                          {matchingConsent && !n.is_read && (
                            <div className="flex space-x-2 mt-2" onClick={e => e.stopPropagation()}>
                              <button onClick={() => handleAction(matchingConsent.id, 'approve', n.id)} className="flex-1 bg-primary-600 hover:bg-primary-700 text-white text-[10px] font-bold py-1.5 rounded transition-colors">
                                Approve
                              </button>
                              <button onClick={() => handleAction(matchingConsent.id, 'revoke', n.id)} className="flex-1 bg-white border border-red-200 text-red-600 hover:bg-red-50 text-[10px] font-bold py-1.5 rounded transition-colors">
                                Deny
                              </button>
                            </div>
                          )}
                        </div>
                      );
                    })
                  )}
                </div>
              </div>
            )}
            
            <Link 
              to={role === 'patient' ? '/patient/profile' : '/doctor/profile'}
              className="flex items-center space-x-3 border-l pl-4 border-slate-200 hover:opacity-80 transition-opacity cursor-pointer group"
              title="View & Edit Profile"
            >
              <div className="h-8 w-8 rounded-full bg-primary-100 group-hover:ring-2 group-hover:ring-primary-400 flex items-center justify-center text-primary-700 font-bold text-sm transition-all shadow-sm">
                {initials}
              </div>
              <span className="text-sm font-semibold text-slate-700 group-hover:text-primary-700 hidden sm:block transition-colors">{userName}</span>
            </Link>

            <button
              onClick={handleLogout}
              className="flex items-center px-3 py-2 rounded-lg text-sm font-medium text-red-600 hover:bg-red-50 transition-colors"
              title="Sign Out"
            >
              <LogOut className="h-4 w-4 sm:mr-1.5 text-red-500" />
              <span className="hidden sm:inline">Sign Out</span>
            </button>
          </div>
        </div>

        {/* Mobile Navigation Bar */}
        <nav className="flex md:hidden items-center space-x-1 px-4 py-2 border-t border-slate-100 overflow-x-auto">
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = item.path === '/patient'
              ? location.pathname === '/patient'
              : location.pathname.startsWith(item.path);
            return (
              <Link
                key={item.name}
                to={item.path}
                className={`flex items-center px-3 py-1.5 rounded-lg text-xs font-medium whitespace-nowrap transition-colors ${
                  isActive 
                    ? 'bg-primary-50 text-primary-700' 
                    : 'text-slate-600 hover:bg-slate-50 hover:text-slate-900'
                }`}
              >
                <Icon className={`mr-1.5 h-4 w-4 ${isActive ? 'text-primary-600' : 'text-slate-400'}`} />
                {item.name}
              </Link>
            );
          })}
        </nav>
      </header>

      {/* Main Content */}
      <main className="flex-1 overflow-y-auto p-6 relative z-10">
        <div className="max-w-7xl mx-auto animate-slide-up">
          <Outlet />
        </div>
      </main>
    </div>
  );
}
