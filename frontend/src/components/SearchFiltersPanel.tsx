import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { Building2, Filter, Globe, MapPin, Plus, Search, Sparkles, UserCheck, X } from 'lucide-react';
import type { SearchFilters } from '../types';

const INDUSTRIES = [
  'Real Estate',
  'Information Technology',
  'Healthcare',
  'Finance',
  'Education',
  'Manufacturing',
  'E-commerce',
  'Marketing',
  'Construction',
  'Automotive',
  'Other',
];

const ROLES = [
  'Founder',
  'Co-Founder',
  'CEO',
  'CTO',
  'CIO',
  'COO',
  'Managing Director',
  'Director',
  'VP',
  'HR Manager',
  'Marketing Manager',
  'Business Development Manager',
];

const COMPANY_SIZES = ['1-10', '10-500', '11-50', '51-200', '201-500', '500+'];
const COMPANY_TYPES = ['', 'Private', 'Startup', 'Public', 'Enterprise', 'Agency'];

interface SearchFiltersPanelProps {
  onSubmit: (filters: SearchFilters) => Promise<void>;
  submitting: boolean;
}

export function SearchFiltersPanel({ onSubmit, submitting }: SearchFiltersPanelProps) {
  const [industry, setIndustry] = useState('Real Estate');
  const [customIndustry, setCustomIndustry] = useState('');
  const [selectedRoles, setSelectedRoles] = useState<string[]>(['Founder', 'CTO']);
  const [customRoleInput, setCustomRoleInput] = useState('');

  const [country, setCountry] = useState('India');
  const [state, setState] = useState('Karnataka');
  const [city, setCity] = useState('Bengaluru');
  const [customLocation, setCustomLocation] = useState('');

  const [companySize, setCompanySize] = useState('10-500');
  const [employeeCount, setEmployeeCount] = useState('');
  const [companyWebsite, setCompanyWebsite] = useState('');
  const [companyType, setCompanyType] = useState('');
  const [yearsInBusiness, setYearsInBusiness] = useState('');

  const [emailAvailable, setEmailAvailable] = useState(false);
  const [phoneAvailable, setPhoneAvailable] = useState(false);
  const [linkedinAvailable, setLinkedinAvailable] = useState(false);
  const [verifiedOnly, setVerifiedOnly] = useState(false);
  const [minLeadScore, setMinLeadScore] = useState(0);
  const [researchMode, setResearchMode] = useState<'auto' | 'live' | 'demo'>('auto');

  const toggleRole = (role: string) => {
    setSelectedRoles((prev) =>
      prev.includes(role) ? prev.filter((r) => r !== role) : [...prev, role]
    );
  };

  const addCustomRole = () => {
    const trimmed = customRoleInput.trim();
    if (trimmed && !selectedRoles.includes(trimmed)) {
      setSelectedRoles((prev) => [...prev, trimmed]);
      setCustomRoleInput('');
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const resolvedIndustry =
      industry === 'Other' && customIndustry.trim() ? customIndustry.trim() : industry;

    await onSubmit({
      industry: resolvedIndustry,
      target_roles: selectedRoles,
      country: country.trim() || undefined,
      state: state.trim() || undefined,
      city: city.trim() || undefined,
      custom_location: customLocation.trim() || undefined,
      company_size: companySize || undefined,
      employee_count: employeeCount.trim() || undefined,
      company_website: companyWebsite.trim() || undefined,
      company_type: companyType || undefined,
      years_in_business: yearsInBusiness ? Number(yearsInBusiness) : null,
      email_available: emailAvailable,
      phone_available: phoneAvailable,
      linkedin_available: linkedinAvailable,
      verified_only: verifiedOnly,
      min_lead_score: minLeadScore,
      research_mode: researchMode,
    });
  };

  return (
    <motion.form
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      onSubmit={handleSubmit}
      className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-2xl shadow-sm p-6 space-y-6"
    >
      <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-200 dark:border-slate-800 pb-4">
        <div>
          <h2 className="text-lg font-bold flex items-center gap-2">
            <Sparkles className="w-5 h-5 text-indigo-500" />
            AI Lead Discovery Engine
          </h2>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
            Configure target industry, decision-maker roles, geography, and qualification thresholds.
          </p>
        </div>

        <div className="flex items-center gap-2 text-xs">
          <span className="text-slate-500 dark:text-slate-400 font-medium">Mode:</span>
          <select
            value={researchMode}
            onChange={(e) => setResearchMode(e.target.value as 'auto' | 'live' | 'demo')}
            aria-label="Research mode"
            className="rounded-lg border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 px-2.5 py-1.5 font-medium"
          >
            <option value="auto">Auto (Live API or Demo Fallback)</option>
            <option value="demo">Demo Sample Mode</option>
            <option value="live">Live Public Search Only</option>
          </select>
        </div>
      </div>

      {/* Industry & Location */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <div>
          <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1.5">
            Target Industry
          </label>
          <select
            value={industry}
            onChange={(e) => setIndustry(e.target.value)}
            className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
          >
            {INDUSTRIES.map((ind) => (
              <option key={ind} value={ind}>
                {ind}
              </option>
            ))}
          </select>
          {industry === 'Other' && (
            <input
              type="text"
              value={customIndustry}
              onChange={(e) => setCustomIndustry(e.target.value)}
              placeholder="Enter custom industry..."
              required
              className="mt-2 w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
            />
          )}
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1.5 flex items-center gap-1">
            <MapPin className="w-3.5 h-3.5 text-indigo-500" /> City
          </label>
          <input
            type="text"
            value={city}
            onChange={(e) => setCity(e.target.value)}
            placeholder="e.g. Bengaluru"
            className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1.5">
            State / Region
          </label>
          <input
            type="text"
            value={state}
            onChange={(e) => setState(e.target.value)}
            placeholder="e.g. Karnataka"
            className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1.5 flex items-center gap-1">
            <Globe className="w-3.5 h-3.5 text-indigo-500" /> Country
          </label>
          <input
            type="text"
            value={country}
            onChange={(e) => setCountry(e.target.value)}
            placeholder="e.g. India"
            className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
        </div>
      </div>

      {/* Job Roles */}
      <div>
        <div className="flex flex-wrap items-center justify-between gap-2 mb-2">
          <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 flex items-center gap-1.5">
            <UserCheck className="w-3.5 h-3.5 text-indigo-500" />
            Target Job Designations ({selectedRoles.length} selected)
          </label>
          <div className="flex items-center gap-1.5">
            <input
              type="text"
              value={customRoleInput}
              onChange={(e) => setCustomRoleInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter') {
                  e.preventDefault();
                  addCustomRole();
                }
              }}
              placeholder="Add custom title..."
              className="rounded-lg border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 px-2.5 py-1 text-xs focus:outline-none focus:ring-2 focus:ring-indigo-500"
            />
            <button
              type="button"
              onClick={addCustomRole}
              className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-slate-200 dark:bg-slate-800 hover:bg-slate-300 dark:hover:bg-slate-700 text-xs font-medium cursor-pointer"
            >
              <Plus className="w-3.5 h-3.5" /> Add
            </button>
          </div>
        </div>

        <div className="flex flex-wrap gap-2">
          {Array.from(new Set([...ROLES, ...selectedRoles])).map((role) => {
            const active = selectedRoles.includes(role);
            return (
              <button
                key={role}
                type="button"
                onClick={() => toggleRole(role)}
                className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-medium transition-all cursor-pointer ${
                  active
                    ? 'bg-indigo-600 text-white shadow-sm'
                    : 'bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300 hover:bg-slate-200 dark:hover:bg-slate-700'
                }`}
              >
                <span>{role}</span>
                {active && <X className="w-3 h-3 opacity-80" />}
              </button>
            );
          })}
        </div>
      </div>

      {/* Company Info */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-6 gap-4 pt-2 border-t border-slate-200 dark:border-slate-800">
        <div>
          <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1.5 flex items-center gap-1">
            <Building2 className="w-3.5 h-3.5 text-indigo-500" /> Company Size
          </label>
          <select
            value={companySize}
            onChange={(e) => setCompanySize(e.target.value)}
            className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 px-3 py-2 text-sm"
          >
            <option value="">Any size</option>
            {COMPANY_SIZES.map((s) => (
              <option key={s} value={s}>
                {s} employees
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1.5">
            Employee Count
          </label>
          <input
            type="text"
            value={employeeCount}
            onChange={(e) => setEmployeeCount(e.target.value)}
            placeholder="e.g. 50-200"
            className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 px-3 py-2 text-sm"
          />
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1.5">
            Custom Location Override
          </label>
          <input
            type="text"
            value={customLocation}
            onChange={(e) => setCustomLocation(e.target.value)}
            placeholder="e.g. Koramangala, Bengaluru"
            className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 px-3 py-2 text-sm"
          />
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1.5">
            Company Website
          </label>
          <input
            type="text"
            value={companyWebsite}
            onChange={(e) => setCompanyWebsite(e.target.value)}
            placeholder="optional domain filter"
            className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 px-3 py-2 text-sm"
          />
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1.5">
            Company Type
          </label>
          <select
            value={companyType}
            onChange={(e) => setCompanyType(e.target.value)}
            className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 px-3 py-2 text-sm"
          >
            {COMPANY_TYPES.map((t) => (
              <option key={t || 'any'} value={t}>
                {t || 'Any type'}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1.5">
            Min Years in Business
          </label>
          <input
            type="number"
            min={0}
            max={200}
            value={yearsInBusiness}
            onChange={(e) => setYearsInBusiness(e.target.value)}
            placeholder="e.g. 3"
            className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 px-3 py-2 text-sm"
          />
        </div>
      </div>

      {/* Additional Filters + Find Leads CTA */}
      <div className="flex flex-wrap items-center justify-between gap-4 pt-2 border-t border-slate-200 dark:border-slate-800">
        <div className="flex flex-wrap items-center gap-4 text-xs">
          <span className="inline-flex items-center gap-1 font-semibold text-slate-600 dark:text-slate-300">
            <Filter className="w-3.5 h-3.5" /> Filters:
          </span>
          {[
            { label: 'Email available', checked: emailAvailable, set: setEmailAvailable },
            { label: 'Phone available', checked: phoneAvailable, set: setPhoneAvailable },
            { label: 'LinkedIn available', checked: linkedinAvailable, set: setLinkedinAvailable },
            { label: 'Verified only', checked: verifiedOnly, set: setVerifiedOnly },
          ].map((chk) => (
            <label key={chk.label} className="inline-flex items-center gap-1.5 cursor-pointer select-none">
              <input
                type="checkbox"
                checked={chk.checked}
                onChange={(e) => chk.set(e.target.checked)}
                className="rounded border-slate-300 text-indigo-600 focus:ring-indigo-500"
              />
              <span>{chk.label}</span>
            </label>
          ))}

          <label className="inline-flex items-center gap-2">
            <span>Min Score:</span>
            <input
              type="number"
              min={0}
              max={100}
              value={minLeadScore}
              onChange={(e) => setMinLeadScore(Number(e.target.value) || 0)}
              className="w-16 rounded-lg border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 px-2 py-1 text-xs"
            />
          </label>
        </div>

        <button
          type="submit"
          disabled={submitting}
          className="inline-flex items-center gap-2 px-6 py-3 rounded-xl bg-gradient-to-r from-indigo-600 to-violet-600 hover:from-indigo-500 hover:to-violet-500 text-white font-semibold text-sm shadow-lg shadow-indigo-600/25 transition-all disabled:opacity-60 cursor-pointer"
        >
          <Search className="w-4 h-4" />
          <span>{submitting ? 'Researching...' : 'Find Leads'}</span>
        </button>
      </div>
    </motion.form>
  );
}
