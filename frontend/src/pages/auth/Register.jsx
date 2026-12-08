import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import axios from 'axios';
import { API_BASE_URL } from '../../api';
import { 
  Activity, 
  Stethoscope, 
  User, 
  ShieldCheck, 
  Lock, 
  Eye, 
  EyeOff, 
  Sparkles, 
  CheckCircle2, 
  Building2, 
  Briefcase, 
  Heart, 
  Calendar, 
  MapPin, 
  Droplet, 
  AlertCircle,
  ArrowRight,
  BadgeCheck
} from 'lucide-react';

export default function Register() {
  const navigate = useNavigate();
  const [role, setRole] = useState('patient'); // 'patient' or 'doctor'

  // Common credentials
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [firstName, setFirstName] = useState('');
  const [lastName, setLastName] = useState('');
  const [showPassword, setShowPassword] = useState(false);

  // Doctor-specific fields
  const [specialty, setSpecialty] = useState('Cardiology');
  const [medicalLicense, setMedicalLicense] = useState('');
  const [hospitalName, setHospitalName] = useState('Metro Health Memorial Hospital');

  // Patient-specific fields
  const [gender, setGender] = useState('female');
  const [dob, setDob] = useState('1990-05-15');
  const [bloodGroup, setBloodGroup] = useState('O+');
  const [address, setAddress] = useState('100 Healthcare Blvd, Suite 400');
  const [emergencyContact, setEmergencyContact] = useState('');

  const [error, setError] = useState('');
  const [success, setSuccess] = useState(false);
  const [loading, setLoading] = useState(false);

  const specialtiesList = [
    'Cardiology',
    'General Medicine',
    'Endocrinology',
    'Neurology',
    'Pulmonology',
    'Nephrology',
    'Oncology',
    'Orthopedics',
    'Pediatrics'
  ];

  const bloodGroups = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-'];

  const hospitalsList = [
    'Metro Health Memorial Hospital',
    'St. Jude Medical Center',
    'University Academic Health',
    'Community Care Regional Clinic'
  ];

  const handleRegister = async (e) => {
    e.preventDefault();
    setError('');

    if (password !== confirmPassword) {
      setError('Passwords do not match. Please re-enter.');
      return;
    }

    if (password.length < 6) {
      setError('Password must be at least 6 characters long.');
      return;
    }

    setLoading(true);

    try {
      const payload = {
        username: username.trim(),
        password,
        role,
        first_name: firstName.trim(),
        last_name: lastName.trim()
      };

      if (role === 'doctor') {
        payload.specialty = specialty;
        payload.hospital_name = hospitalName;
        payload.license_no = medicalLicense;
      } else {
        payload.gender = gender;
        payload.dob = dob;
        payload.blood_group = bloodGroup;
        payload.address = address;
        payload.hospital_name = hospitalName;
      }

      await axios.post(`${API_BASE_URL}register/`, payload);
      setSuccess(true);
      setTimeout(() => {
        navigate('/login');
      }, 1600);
    } catch (err) {
      console.error(err);
      setError(err.response?.data?.error || 'Registration failed. Please check your details.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-slate-50 relative overflow-hidden py-12 px-4 sm:px-6 lg:px-8">
      {/* Background Glow Blobs */}
      <div className={`absolute top-[-10%] left-[-10%] w-[550px] h-[550px] rounded-full mix-blend-multiply filter blur-3xl opacity-40 transition-colors duration-700 animate-blob ${
        role === 'doctor' ? 'bg-teal-300' : 'bg-blue-300'
      }`}></div>
      <div className={`absolute bottom-[-10%] right-[-10%] w-[550px] h-[550px] rounded-full mix-blend-multiply filter blur-3xl opacity-40 transition-colors duration-700 animate-blob animation-delay-2000 ${
        role === 'doctor' ? 'bg-emerald-200' : 'bg-indigo-300'
      }`}></div>

      <div className="w-full max-w-4xl relative z-10">
        {/* Brand Header */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center p-3.5 bg-white rounded-2xl shadow-md border border-slate-100 mb-4 ring-8 ring-white/60">
            <Activity className={`w-8 h-8 ${role === 'doctor' ? 'text-teal-600' : 'text-blue-600'}`} />
          </div>
          <h1 className="text-3xl sm:text-4xl font-black text-slate-900 tracking-tight">
            EHR Platform Registration
          </h1>
          <p className="mt-2 text-sm text-slate-600 max-w-md mx-auto">
            Create an encrypted clinical account to securely manage or access health records.
          </p>

          {/* Role Selection Tabs */}
          <div className="mt-6 flex justify-center">
            <div className="bg-slate-200/80 p-1.5 rounded-2xl flex max-w-md w-full border border-slate-300/60 shadow-inner">
              <button
                type="button"
                onClick={() => { setRole('patient'); setError(''); }}
                className={`flex-1 py-3 px-4 rounded-xl font-bold text-sm flex items-center justify-center gap-2.5 transition-all duration-200 ${
                  role === 'patient'
                    ? 'bg-white text-blue-700 shadow-md shadow-blue-500/10'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                <User className="w-4 h-4" />
                <span>Patient Account</span>
              </button>
              <button
                type="button"
                onClick={() => { setRole('doctor'); setError(''); }}
                className={`flex-1 py-3 px-4 rounded-xl font-bold text-sm flex items-center justify-center gap-2.5 transition-all duration-200 ${
                  role === 'doctor'
                    ? 'bg-white text-teal-700 shadow-md shadow-teal-500/10'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                <Stethoscope className="w-4 h-4" />
                <span>Doctor / Clinician</span>
              </button>
            </div>
          </div>
        </div>

        {/* Main Registration Card */}
        <div className="bg-white/95 backdrop-blur-xl rounded-3xl shadow-xl border border-slate-200/80 overflow-hidden">
          {/* Status Header Banner */}
          <div className={`py-3.5 px-6 sm:px-8 border-b flex items-center justify-between text-xs font-bold ${
            role === 'doctor' 
              ? 'bg-teal-50/70 border-teal-100 text-teal-800' 
              : 'bg-blue-50/70 border-blue-100 text-blue-800'
          }`}>
            <div className="flex items-center gap-2">
              <ShieldCheck className="w-4 h-4" />
              <span>
                {role === 'doctor' 
                  ? 'Physician Credential Verification & Registry' 
                  : 'Encrypted Personal Health Record Identity'}
              </span>
            </div>
            <span className="hidden sm:inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-white/80 border border-slate-200 text-[11px]">
              <Sparkles className="w-3 h-3 text-amber-500" />
              HIPAA Compliant
            </span>
          </div>

          <form onSubmit={handleRegister} className="p-6 sm:p-10 space-y-6">
            {error && (
              <div className="p-4 rounded-2xl bg-red-50 border border-red-200 text-red-700 text-sm font-semibold flex items-center gap-3 animate-shake">
                <AlertCircle className="w-5 h-5 flex-shrink-0" />
                <span>{error}</span>
              </div>
            )}

            {success && (
              <div className="p-4 rounded-2xl bg-emerald-50 border border-emerald-200 text-emerald-800 text-sm font-bold flex items-center gap-3 animate-fade-in">
                <CheckCircle2 className="w-5 h-5 text-emerald-600 flex-shrink-0" />
                <span>Account created successfully! Redirecting to login portal...</span>
              </div>
            )}

            {/* Section 1: Basic Identity */}
            <div>
              <h3 className="text-xs font-black uppercase tracking-wider text-slate-400 mb-4 flex items-center gap-2">
                <BadgeCheck className="w-4 h-4 text-slate-400" />
                Personal Information
              </h3>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-bold text-slate-700 mb-1.5">First Name *</label>
                  <input
                    type="text"
                    required
                    value={firstName}
                    onChange={(e) => setFirstName(e.target.value)}
                    placeholder={role === 'doctor' ? "Marcus" : "Jane"}
                    className="w-full px-4 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-slate-400/20 text-sm font-medium bg-slate-50/50 focus:bg-white transition-all"
                  />
                </div>
                <div>
                  <label className="block text-xs font-bold text-slate-700 mb-1.5">Last Name *</label>
                  <input
                    type="text"
                    required
                    value={lastName}
                    onChange={(e) => setLastName(e.target.value)}
                    placeholder={role === 'doctor' ? "Vance" : "Smith"}
                    className="w-full px-4 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-slate-400/20 text-sm font-medium bg-slate-50/50 focus:bg-white transition-all"
                  />
                </div>
              </div>
            </div>

            {/* Section 2: Account Authentication */}
            <div>
              <h3 className="text-xs font-black uppercase tracking-wider text-slate-400 mb-4 flex items-center gap-2">
                <Lock className="w-4 h-4 text-slate-400" />
                Account Credentials
              </h3>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                <div>
                  <label className="block text-xs font-bold text-slate-700 mb-1.5">Username *</label>
                  <input
                    type="text"
                    required
                    value={username}
                    onChange={(e) => setUsername(e.target.value)}
                    placeholder={role === 'doctor' ? "dr_vance" : "janesmith99"}
                    className="w-full px-4 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-slate-400/20 text-sm font-medium bg-slate-50/50 focus:bg-white transition-all"
                  />
                </div>
                <div>
                  <label className="block text-xs font-bold text-slate-700 mb-1.5">Password *</label>
                  <div className="relative">
                    <input
                      type={showPassword ? 'text' : 'password'}
                      required
                      value={password}
                      onChange={(e) => setPassword(e.target.value)}
                      placeholder="••••••••"
                      className="w-full px-4 py-2.5 pr-10 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-slate-400/20 text-sm font-medium bg-slate-50/50 focus:bg-white transition-all"
                    />
                    <button
                      type="button"
                      onClick={() => setShowPassword(!showPassword)}
                      className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600"
                    >
                      {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                    </button>
                  </div>
                </div>
                <div>
                  <label className="block text-xs font-bold text-slate-700 mb-1.5">Confirm Password *</label>
                  <input
                    type={showPassword ? 'text' : 'password'}
                    required
                    value={confirmPassword}
                    onChange={(e) => setConfirmPassword(e.target.value)}
                    placeholder="••••••••"
                    className="w-full px-4 py-2.5 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-slate-400/20 text-sm font-medium bg-slate-50/50 focus:bg-white transition-all"
                  />
                </div>
              </div>
            </div>

            {/* Section 3: Role-Specific Clinical Details */}
            {role === 'doctor' ? (
              <div className="p-5 rounded-2xl bg-teal-50/50 border border-teal-100 space-y-4">
                <h3 className="text-xs font-black uppercase tracking-wider text-teal-800 flex items-center gap-2">
                  <Stethoscope className="w-4 h-4 text-teal-600" />
                  Clinical & Hospital Credentials
                </h3>
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                  <div>
                    <label className="block text-xs font-bold text-slate-700 mb-1.5 flex items-center gap-1">
                      <Briefcase className="w-3.5 h-3.5 text-teal-600" />
                      Specialty
                    </label>
                    <select
                      value={specialty}
                      onChange={(e) => setSpecialty(e.target.value)}
                      className="w-full px-4 py-2.5 rounded-xl border border-slate-200 bg-white text-sm font-medium focus:ring-2 focus:ring-teal-500/20"
                    >
                      {specialtiesList.map((spec) => (
                        <option key={spec} value={spec}>{spec}</option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="block text-xs font-bold text-slate-700 mb-1.5 flex items-center gap-1">
                      <Building2 className="w-3.5 h-3.5 text-teal-600" />
                      Affiliated Hospital
                    </label>
                    <select
                      value={hospitalName}
                      onChange={(e) => setHospitalName(e.target.value)}
                      className="w-full px-4 py-2.5 rounded-xl border border-slate-200 bg-white text-sm font-medium focus:ring-2 focus:ring-teal-500/20"
                    >
                      {hospitalsList.map((hosp) => (
                        <option key={hosp} value={hosp}>{hosp}</option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="block text-xs font-bold text-slate-700 mb-1.5">Medical License / NPI #</label>
                    <input
                      type="text"
                      value={medicalLicense}
                      onChange={(e) => setMedicalLicense(e.target.value)}
                      placeholder="MD-8492041"
                      className="w-full px-4 py-2.5 rounded-xl border border-slate-200 bg-white text-sm font-medium focus:ring-2 focus:ring-teal-500/20"
                    />
                  </div>
                </div>
              </div>
            ) : (
              <div className="p-5 rounded-2xl bg-blue-50/50 border border-blue-100 space-y-4">
                <h3 className="text-xs font-black uppercase tracking-wider text-blue-800 flex items-center gap-2">
                  <Heart className="w-4 h-4 text-blue-600" />
                  Health & Baseline Demographics
                </h3>
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                  <div>
                    <label className="block text-xs font-bold text-slate-700 mb-1.5 flex items-center gap-1">
                      <Calendar className="w-3.5 h-3.5 text-blue-600" />
                      Date of Birth
                    </label>
                    <input
                      type="date"
                      value={dob}
                      onChange={(e) => setDob(e.target.value)}
                      className="w-full px-4 py-2.5 rounded-xl border border-slate-200 bg-white text-sm font-medium focus:ring-2 focus:ring-blue-500/20"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-bold text-slate-700 mb-1.5 flex items-center gap-1">
                      <User className="w-3.5 h-3.5 text-blue-600" />
                      Gender
                    </label>
                    <select
                      value={gender}
                      onChange={(e) => setGender(e.target.value)}
                      className="w-full px-4 py-2.5 rounded-xl border border-slate-200 bg-white text-sm font-medium focus:ring-2 focus:ring-blue-500/20"
                    >
                      <option value="female">Female</option>
                      <option value="male">Male</option>
                      <option value="other">Other / Non-binary</option>
                    </select>
                  </div>
                  <div>
                    <label className="block text-xs font-bold text-slate-700 mb-1.5 flex items-center gap-1">
                      <Droplet className="w-3.5 h-3.5 text-red-500" />
                      Blood Group
                    </label>
                    <select
                      value={bloodGroup}
                      onChange={(e) => setBloodGroup(e.target.value)}
                      className="w-full px-4 py-2.5 rounded-xl border border-slate-200 bg-white text-sm font-medium focus:ring-2 focus:ring-blue-500/20"
                    >
                      {bloodGroups.map((bg) => (
                        <option key={bg} value={bg}>{bg}</option>
                      ))}
                    </select>
                  </div>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 pt-2">
                  <div>
                    <label className="block text-xs font-bold text-slate-700 mb-1.5 flex items-center gap-1">
                      <MapPin className="w-3.5 h-3.5 text-blue-600" />
                      Residential Address
                    </label>
                    <input
                      type="text"
                      value={address}
                      onChange={(e) => setAddress(e.target.value)}
                      placeholder="123 Health Ave, New York, NY"
                      className="w-full px-4 py-2.5 rounded-xl border border-slate-200 bg-white text-sm font-medium focus:ring-2 focus:ring-blue-500/20"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-bold text-slate-700 mb-1.5 flex items-center gap-1">
                      <Building2 className="w-3.5 h-3.5 text-blue-600" />
                      Primary Hospital Network
                    </label>
                    <select
                      value={hospitalName}
                      onChange={(e) => setHospitalName(e.target.value)}
                      className="w-full px-4 py-2.5 rounded-xl border border-slate-200 bg-white text-sm font-medium focus:ring-2 focus:ring-blue-500/20"
                    >
                      {hospitalsList.map((hosp) => (
                        <option key={hosp} value={hosp}>{hosp}</option>
                      ))}
                    </select>
                  </div>
                </div>
              </div>
            )}

            {/* Terms & Submit */}
            <div className="pt-2">
              <button
                type="submit"
                disabled={loading || success}
                className={`w-full py-4 rounded-2xl text-white font-extrabold text-sm shadow-xl flex items-center justify-center gap-2 transition-all duration-200 ${
                  role === 'doctor'
                    ? 'bg-gradient-to-r from-teal-600 to-emerald-600 hover:from-teal-700 hover:to-emerald-700 shadow-teal-500/25'
                    : 'bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 shadow-blue-500/25'
                } disabled:opacity-60 cursor-pointer`}
              >
                {loading ? (
                  <span>Encrypting & Registering...</span>
                ) : (
                  <>
                    <span>Create {role === 'doctor' ? 'Doctor' : 'Patient'} Account</span>
                    <ArrowRight className="w-4 h-4" />
                  </>
                )}
              </button>
            </div>

            <div className="text-center text-xs text-slate-500 pt-2">
              Already registered on the platform?{' '}
              <Link to="/login" className="font-bold text-slate-800 hover:text-slate-950 underline underline-offset-4">
                Sign In to Portal
              </Link>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
}
