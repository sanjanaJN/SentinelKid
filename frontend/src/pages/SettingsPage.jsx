import { useCallback, useEffect, useState } from 'react';
import { CheckCircle2, Laptop, Save, Trash2 } from 'lucide-react';
import AppShell from '../components/AppShell';
import { SkeletonCard } from '../components/SkeletonCard';
import { useAuth } from '../context/AuthContext';
import { apiRequest } from '../services/api';

const AGE_PRESET_GUIDANCE = {
  under_7: {
    mult: '1.35x sensitivity',
    note: 'Strict early-childhood protection: pauses mild conflict, scary visuals, and strong language early.',
  },
  '7_10': {
    mult: '1.20x sensitivity',
    note: 'Primary school filter: blocks intense fighting, weapons, graphic scenes, and abusive speech.',
  },
  '11_13': {
    mult: '1.05x sensitivity',
    note: 'Pre-teen filter: balances educational context while pausing graphic harm, threats, and NSFW.',
  },
  '14_16': {
    mult: '0.92x sensitivity',
    note: 'Teen filter: allows mild action/news context while blocking explicit adult content and severe violence.',
  },
  '17_plus': {
    mult: '0.78x sensitivity',
    note: 'Older teen filter: focuses intervention on extreme violence, threats, and explicit NSFW content.',
  },
};

const CATEGORIES = [
  { id: 'adult_nsfw', label: 'Adult / NSFW' },
  { id: 'physical_violence', label: 'Physical violence' },
  { id: 'blood_graphic', label: 'Blood & graphic scenes' },
  { id: 'weapons_violence', label: 'Weapons violence' },
  { id: 'disturbing_visuals', label: 'Disturbing visuals' },
  { id: 'dangerous_age_inappropriate', label: 'Dangerous / age-inappropriate' },
  { id: 'abusive_language', label: 'Abusive language' },
  { id: 'threatening_language', label: 'Threatening language' },
];

export default function SettingsPage() {
  const { parentToken, childrenList, activeChildId, refreshParentData } = useAuth();
  const targetChildId = activeChildId || childrenList[0]?.id || '';

  const [settings, setSettings] = useState(null);
  const [devices, setDevices] = useState([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [savedMsg, setSavedMsg] = useState('');
  const [error, setError] = useState('');

  const loadSettings = useCallback(async () => {
    if (!parentToken) return;
    setLoading(true);
    try {
      const devs = await apiRequest('/api/devices', { token: parentToken });
      setDevices(devs);
      if (targetChildId) {
        const s = await apiRequest(`/api/children/${targetChildId}/settings`, { token: parentToken });
        setSettings(s);
      } else {
        setSettings(null);
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, [parentToken, targetChildId]);

  useEffect(() => {
    loadSettings();
  }, [loadSettings]);

  const toggleRestricted = (catId) => {
    setSettings((prev) => {
      const current = new Set(prev.restricted_categories || []);
      if (current.has(catId)) current.delete(catId);
      else current.add(catId);
      return { ...prev, restricted_categories: Array.from(current) };
    });
  };

  const handleSave = async (e) => {
    e.preventDefault();
    if (!targetChildId || !settings) return;
    setSaving(true);
    setSavedMsg('');
    setError('');
    try {
      const updated = await apiRequest(`/api/children/${targetChildId}/settings`, {
        method: 'PUT',
        token: parentToken,
        body: {
          monitoring_enabled: settings.monitoring_enabled,
          age_group: settings.age_group,
          sensitivity: settings.sensitivity,
          restricted_categories: settings.restricted_categories,
          daily_screen_time_limit_minutes: Number(settings.daily_screen_time_limit_minutes),
          notify_on_low: settings.notify_on_low,
          notify_on_high: settings.notify_on_high,
          notify_on_critical: settings.notify_on_critical,
          notify_on_extreme: settings.notify_on_extreme,
          auto_block_high: settings.auto_block_high,
          auto_block_low: settings.auto_block_low,
          sound_alerts_enabled: settings.sound_alerts_enabled,
          browser_notifications_enabled: settings.browser_notifications_enabled,
          frame_sample_interval_seconds: Number(settings.frame_sample_interval_seconds),
        },
      });
      setSettings(updated);
      setSavedMsg('Parental controls saved.');
      await refreshParentData();
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  };

  const handleRevokeDevice = async (deviceId) => {
    try {
      await apiRequest(`/api/devices/${deviceId}`, { method: 'DELETE', token: parentToken });
      await loadSettings();
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <AppShell
      title="Parental Controls &amp; Paired Devices"
      subtitle="Adjust age sensitivity, screen-time limits, restricted categories, and connected extensions."
    >
      {error && (
        <div className="rounded-panel bg-status-offline/12 border border-status-offline/40 px-4 py-3 text-sm text-status-offline">
          {error}
        </div>
      )}

      {savedMsg && (
        <div className="rounded-panel bg-status-active/12 border border-status-active/40 px-4 py-3 text-sm text-status-active flex items-center gap-2">
          <CheckCircle2 className="w-4 h-4" />
          <span>{savedMsg}</span>
        </div>
      )}

      {loading ? (
        <SkeletonCard rows={6} />
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
          {/* Parental Controls Form */}
          <div className="lg:col-span-7 rounded-panel bg-bg-card border border-border-subtle p-6">
            {!settings ? (
              <p className="text-sm text-ink-secondary">
                Create a child profile from Overview to configure parental rules.
              </p>
            ) : (
              <form onSubmit={handleSave} className="space-y-6">
                <div className="flex items-center justify-between border-b border-border-subtle pb-4">
                  <div>
                    <h2 className="font-display text-xl font-semibold text-ink-primary">
                      Monitoring Policy
                    </h2>
                    <p className="text-xs text-ink-secondary">
                      Applies to {childrenList.find((c) => c.id === targetChildId)?.name || 'selected child'}
                    </p>
                  </div>
                  <label className="inline-flex items-center gap-2 text-sm text-ink-primary cursor-pointer">
                    <input
                      type="checkbox"
                      checked={settings.monitoring_enabled}
                      onChange={(e) => setSettings({ ...settings, monitoring_enabled: e.target.checked })}
                      className="accent-accent"
                    />
                    <span>Monitoring enabled</span>
                  </label>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                  <div>
                    <label className="block text-xs font-medium text-ink-secondary mb-1.5">
                      Age group
                    </label>
                    <select
                      value={settings.age_group}
                      onChange={(e) => setSettings({ ...settings, age_group: e.target.value })}
                      className="w-full rounded-lg bg-bg-base border border-border-subtle px-3 py-2 text-sm text-ink-primary"
                    >
                      <option value="under_7">Under 7</option>
                      <option value="7_10">7-10</option>
                      <option value="11_13">11-13</option>
                      <option value="14_16">14-16</option>
                      <option value="17_plus">17+</option>
                    </select>
                  </div>

                  <div>
                    <label className="block text-xs font-medium text-ink-secondary mb-1.5">
                      Content sensitivity
                    </label>
                    <select
                      value={settings.sensitivity}
                      onChange={(e) => setSettings({ ...settings, sensitivity: e.target.value })}
                      className="w-full rounded-lg bg-bg-base border border-border-subtle px-3 py-2 text-sm text-ink-primary"
                    >
                      <option value="low">Low</option>
                      <option value="medium">Medium</option>
                      <option value="high">High</option>
                      <option value="strict">Strict</option>
                    </select>
                  </div>

                  <div>
                    <label className="block text-xs font-medium text-ink-secondary mb-1.5">
                      Daily limit (minutes)
                    </label>
                    <input
                      type="number"
                      min={10}
                      max={720}
                      value={settings.daily_screen_time_limit_minutes}
                      onChange={(e) =>
                        setSettings({ ...settings, daily_screen_time_limit_minutes: e.target.value })
                      }
                      className="w-full rounded-lg bg-bg-base border border-border-subtle px-3 py-2 text-sm text-ink-primary font-mono"
                    />
                  </div>
                </div>

                {AGE_PRESET_GUIDANCE[settings.age_group] && (
                  <div className="rounded-xl bg-maroon-900/45 border border-maroon-700/80 px-4 py-3 text-xs space-y-1">
                    <div className="flex items-center justify-between">
                      <span className="font-semibold text-ink-primary">Age Filtering Profile</span>
                      <span className="font-mono text-violet-brand">
                        {AGE_PRESET_GUIDANCE[settings.age_group].mult}
                      </span>
                    </div>
                    <p className="text-ink-secondary">
                      {AGE_PRESET_GUIDANCE[settings.age_group].note}
                    </p>
                  </div>
                )}

                {/* Restricted Categories */}
                <div className="space-y-2.5">
                  <p className="text-xs font-medium text-ink-secondary">Restricted Content Categories</p>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                    {CATEGORIES.map((cat) => {
                      const active = (settings.restricted_categories || []).includes(cat.id);
                      return (
                        <label
                          key={cat.id}
                          className={`flex items-center gap-2.5 rounded-lg border px-3 py-2 text-xs cursor-pointer ${
                            active
                              ? 'border-maroon-500 bg-maroon-900/50 text-ink-primary'
                              : 'border-border-subtle bg-bg-base text-ink-secondary'
                          }`}
                        >
                          <input
                            type="checkbox"
                            checked={active}
                            onChange={() => toggleRestricted(cat.id)}
                            className="accent-accent"
                          />
                          <span>{cat.label}</span>
                        </label>
                      );
                    })}
                  </div>
                </div>

                {/* Notification & Blocking Preferences */}
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
                  {[
                    { key: 'auto_block_high', label: 'Automatically pause HIGH risk videos' },
                    { key: 'auto_block_low', label: 'Automatically pause LOW risk videos' },
                    { key: 'sound_alerts_enabled', label: 'Play distinct severity sounds' },
                    { key: 'browser_notifications_enabled', label: 'Send browser push notifications' },
                  ].map((item) => (
                    <label
                      key={item.key}
                      className="flex items-center gap-2.5 rounded-lg bg-bg-base border border-border-subtle px-3 py-2.5 text-ink-secondary cursor-pointer"
                    >
                      <input
                        type="checkbox"
                        checked={Boolean(settings[item.key])}
                        onChange={(e) => setSettings({ ...settings, [item.key]: e.target.checked })}
                        className="accent-accent"
                      />
                      <span>{item.label}</span>
                    </label>
                  ))}
                </div>

                <button
                  type="submit"
                  disabled={saving}
                  className="inline-flex items-center gap-2 rounded-lg bg-accent hover:bg-accent-hover disabled:opacity-60 px-5 py-2.5 text-sm font-semibold text-bg-base"
                >
                  <Save className="w-4 h-4" strokeWidth={1.8} />
                  <span>{saving ? 'Saving...' : 'Save parental controls'}</span>
                </button>
              </form>
            )}
          </div>

          {/* Paired Chrome Devices */}
          <div className="lg:col-span-5 rounded-panel bg-bg-card border border-border-subtle p-6 space-y-4">
            <h2 className="font-display text-xl font-semibold text-ink-primary flex items-center gap-2">
              <Laptop className="w-5 h-5 text-accent" strokeWidth={1.75} />
              <span>Paired Extension Devices</span>
            </h2>
            {devices.length === 0 ? (
              <p className="text-xs text-ink-muted">
                No devices created yet. Use &ldquo;Pair a device&rdquo; on the Overview page.
              </p>
            ) : (
              <div className="space-y-3">
                {devices.map((dev) => (
                  <div
                    key={dev.id}
                    className="rounded-xl bg-bg-base border border-border-subtle p-4 flex items-start justify-between gap-3"
                  >
                    <div className="space-y-1 min-w-0">
                      <p className="text-sm font-medium text-ink-primary truncate">{dev.device_name}</p>
                      <p className="text-xs text-ink-secondary">
                        Child: {dev.child_name} · Status:{' '}
                        <span
                          className={`font-mono uppercase ${
                            dev.status === 'online'
                              ? 'text-status-active'
                              : dev.status === 'limited'
                              ? 'text-status-limited'
                              : 'text-status-offline'
                          }`}
                        >
                          {dev.status}
                        </span>
                      </p>
                      <p className="text-[11px] font-mono text-ink-muted">
                        Last heartbeat:{' '}
                        {dev.last_heartbeat ? new Date(dev.last_heartbeat).toLocaleString() : 'Never'}
                      </p>
                    </div>
                    <button
                      type="button"
                      onClick={() => handleRevokeDevice(dev.id)}
                      title="Revoke device"
                      className="rounded-lg p-2 text-ink-muted hover:bg-bg-raised hover:text-status-offline"
                    >
                      <Trash2 className="w-4 h-4" strokeWidth={1.75} />
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}
    </AppShell>
  );
}
