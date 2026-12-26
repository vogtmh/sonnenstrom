const labels = {
  de: { pv: 'PV-Anlage', total: 'Speicher gesamt', batteries: 'Speicher', consumers: 'Verbraucher', today: 'heute', full: h => `Voll in ${h} Stunden`, left: h => `${h} Stunden verbleibend`, charging: 'Lädt', waiting: 'Wartet', unknown: 'Keine Messwerte', offline: 'Offline', target: 'Soll', simulation: 'Simulation', on: 'Steuerung aktiv' },
  en: { pv: 'Solar PV', total: 'Total storage', batteries: 'Storage', consumers: 'Consumer', today: 'today', full: h => `Full in ${h} hours`, left: h => `${h} hours remaining`, charging: 'Charging', waiting: 'Waiting', unknown: 'No readings available', offline: 'Offline', target: 'Target', simulation: 'Simulation', on: 'Control active' },
};

const escapeHtml = value => String(value ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const level = soc => soc < 20 ? 'low' : soc < 60 ? 'medium' : 'high';
const valid = Number.isFinite;

function batteryIcon(soc, charging) {
  const fill = valid(soc) ? Math.max(0, Math.min(soc, 100)) * .12 : 0;
  return `<svg class="battery ${valid(soc) ? level(Math.round(soc)) : ''}" viewBox="0 0 24 24" aria-hidden="true">
    <rect x="3" y="6" width="16" height="12" rx="2"/><path d="M19 10h2v4h-2"/>
    <rect class="fill" x="5" y="8" width="${fill}" height="8" rx="1"/>
    ${charging ? '<g class="bolt"><circle cx="18" cy="6" r="6"/><path d="M18.6 1.2l-4 5.8h3l-.4 3.8 4.3-5.8h-3.1z"/></g>' : ''}
    </svg>`;
}

class SonnenstromCard extends HTMLElement {
  static getStubConfig() { return { entity: 'sensor.sonnenstrom_status' }; }
  static getConfigElement() { return document.createElement('sonnenstrom-card-editor'); }

  setConfig(config) {
    if (!config.entity) throw new Error('Select a Sonnenstrom status entity');
    this.config = config;
    this.render(true);
  }

  set hass(hass) { this._hass = hass; this.render(); }

  // Admins get the device page; everyone else (or rows without a device) the entity's more-info dialog.
  open(device, entity) {
    if (device && this._hass?.user?.is_admin) {
      window.history.pushState(null, '', `/config/devices/device/${encodeURIComponent(device)}`);
      window.dispatchEvent(new CustomEvent('location-changed', { detail: { replace: false } }));
    } else if (entity) {
      this.dispatchEvent(new CustomEvent('hass-more-info', { detail: { entityId: entity }, bubbles: true, composed: true }));
    }
  }

  render(force = false) {
    if (!this.config || !this._hass) return;
    const state = this._hass.states[this.config.entity];
    const language = this._hass.language || 'en';
    const data = state?.state === 'unavailable' ? null : state?.attributes;
    const settings = this._hass.user?.is_admin === true;
    const snapshot = JSON.stringify([language, data, settings]);
    if (!force && this.snapshot === snapshot) return;
    this.snapshot = snapshot;
    const root = this.shadowRoot || this.attachShadow({ mode: 'open' });
    const t = labels[language.split('-')[0]] || labels.en;
    const n = (value, decimals = 0) => valid(value) ? new Intl.NumberFormat(language, {
      minimumFractionDigits: decimals, maximumFractionDigits: decimals,
    }).format(value) : '—';
    const watts = value => valid(value) ? `${n(value)} W` : '—';
    const energy = value => valid(value) ? `${n(value, 1)} kWh` : '—';
    const daily = value => valid(value) && Math.round(value * 10) > 0 ? `<small>${energy(value)} ${t.today}</small>` : '';
    const section = (key, body) => this.config[`show_${key}`] !== false && body
      ? `<section><h3>${t[key]}</h3>${body}</section>` : '';
    const progress = (value, max, label, cls, ratio = 0) => valid(value) && max > 0
      ? `<progress class="${cls}" style="--ratio:${ratio}%" value="${Math.max(0, Math.min(value, max))}" max="${max}" aria-label="${label}"></progress>` : '';
    const batteries = data?.batteries || [];
    const consumers = (data?.consumers || []).filter(item => !item.battery);
    const pv = data?.pv;
    const capacity = batteries.reduce((sum, item) => sum + item.capacity, 0);
    const available = batteries.every(item => valid(item.available))
      ? batteries.reduce((sum, item) => sum + item.available, 0) : null;
    const soc = valid(available) && capacity > 0 ? Math.round(100 * available / capacity) : null;
    const mode = data?.mode || 'off';
    const target = item => mode !== 'off' && valid(item.target) && item.target !== 0 ? `<small class="target">${mode === 'simulation' ? t.simulation : t.target}: ${item.target > 0 ? '+' : ''}${watts(item.target)}</small>` : '';
    const link = item => item?.device_id || item?.entity
      ? ` role="button" tabindex="0" data-device="${escapeHtml(item.device_id || '')}" data-entity="${escapeHtml(item.entity || '')}"` : '';
    const offline = item => item.offline ? `<small class="offline">${t.offline}</small>` : '';
    const lastKnown = flag => flag ? `<small>${language.split('-')[0] === 'de' ? 'Zuletzt bekannt' : 'Last known'}</small>` : '';
    const content = [
      section('pv', pv && `<div class="line"${link(pv)}><strong>${watts(pv.power)}</strong>${daily(pv.daily)}</div>${lastKnown(valid(pv.power) && pv.power_stale)}${progress(pv.power, pv.max, t.pv, 'solar', Math.min(100, 100 * pv.power / pv.max))}`),
      section('total', capacity > 0 && `<div class="line"><strong class="${valid(soc) ? level(soc) : ''}">${valid(soc) ? `${n(soc)} %` : '—'}</strong><small>${energy(available)} / ${energy(capacity)}</small></div>${lastKnown(valid(soc) && batteries.some(item => item.soc_stale))}${progress(soc, 100, t.total, level(soc))}`),
      section('batteries', batteries.length && batteries.map(item => `<div class="row"${link(item)}>
        ${batteryIcon(item.soc, item.power >= 10)}<div class="device">${escapeHtml(item.name)}${valid(item.minutes) && item.minutes >= 0 ? `<small>${(item.power > 0 ? t.full : t.left)(n(item.minutes / 60, 1))}</small>` : ''}</div>
        <div class="reading"><strong>${valid(item.soc) ? `${n(item.soc)} %` : '—'}</strong><small>${watts(item.power)} · ${energy(item.available)}</small>${daily(item.daily)}${lastKnown(item.soc_stale || item.power_stale)}${offline(item)}${target(item)}</div></div>`).join('')),
      section('consumers', consumers.length && consumers.map(item => `<div class="row"${link(item)}>
        <ha-icon icon="mdi:ev-station"></ha-icon>
        <div class="device">${escapeHtml(item.name)}${item.power_stale ? lastKnown(true) : `<small>${!valid(item.power) ? '—' : item.power >= 10 ? t.charging : t.waiting}</small>`}</div>
        <div class="reading"><strong>${watts(item.power)}</strong>${daily(item.daily)}${offline(item)}${target(item)}</div></div>`).join('')),
    ].filter(Boolean).join('');
    root.innerHTML = `<style>
      ha-card { color:var(--primary-text-color); }
      h2 { margin:0; padding:14px 16px 0; font-size:18px; font-weight:600; }
      h3 { margin:0 0 6px; font-size:14px; }
      section { padding:12px 16px; } section + section { border-top:1px solid var(--divider-color,#ddd); }
      .row,.line { display:flex; align-items:center; justify-content:space-between; gap:8px; }
      .row { min-height:44px; padding:4px 0; } .row + .row { border-top:1px solid var(--divider-color,#ddd); }
      .line strong { font-size:20px; } small { display:block; color:var(--secondary-text-color); }
      .device { flex:1; min-width:0; overflow-wrap:anywhere; } .reading { text-align:right; }
      .low { --ink:#c84640; } .medium { --ink:#b46614; } .high { --ink:#3c9853; }
      .line strong { color:var(--ink,var(--primary-text-color)); }
      svg,ha-icon { flex:0 0 24px; width:24px; height:24px; }
      svg { fill:none; stroke:var(--ink,var(--secondary-text-color)); stroke-width:1.6; }
      .fill,.bolt { fill:var(--ink,var(--secondary-text-color)); stroke:none; }
      .bolt circle { fill:var(--ha-card-background,var(--card-background-color,#fff)); }
      .bolt { animation:pulse 2.8s ease-in-out infinite; }
      @keyframes pulse { 0%,100% { opacity:0; } 30%,70% { opacity:1; } }
      @media(prefers-reduced-motion:reduce) { .bolt { animation:none; } }
      progress { appearance:none; width:100%; height:5px; border:0; background:var(--divider-color,#ddd); border-radius:4px; overflow:hidden; }
      progress::-webkit-progress-bar { background:var(--divider-color,#ddd); }
      progress::-webkit-progress-value { background:var(--ink,var(--primary-color)); }
      progress::-moz-progress-bar { background:var(--ink,var(--primary-color)); }
      .solar { --ink:color-mix(in srgb,#777,#ffdf00 var(--ratio)); }
      header { display:flex; align-items:center; padding:8px 16px; gap:8px; }
      header h2 { margin:0; padding:0; }
      header .mode { font-size:12px; padding:2px 8px; border-radius:10px; background:var(--primary-color); color:var(--text-primary-color,#fff); }
      .offline { color:var(--warning-color,#b46614); } .target { color:var(--primary-color); }
      [role=button] { cursor:pointer; border-radius:8px; margin-inline:-8px; padding-inline:8px; } [role=button]:hover { background:var(--secondary-background-color,rgba(127,127,127,.1)); }
      [role=button]:focus-visible { outline:2px solid var(--primary-color); outline-offset:2px; }
      header a { margin-inline-start:auto; color:var(--secondary-text-color); padding:4px; }
    </style><ha-card>${settings || this.config.title || mode !== 'off' ? `<header>${this.config.title ? `<h2>${escapeHtml(this.config.title)}</h2>` : ''}${mode !== 'off' ? `<span class="mode">${t[mode]}</span>` : ''}${settings ? `<a href="/sonnenstrom-settings" aria-label="${language.startsWith('de') ? 'Sonnenstrom konfigurieren' : 'Configure Sonnenstrom'}"><ha-icon icon="mdi:cog-outline"></ha-icon></a>` : ''}</header>` : ''}${content || `<section>${t.unknown}</section>`}</ha-card>`;
    for (const el of root.querySelectorAll('[role=button]')) {
      const open = () => this.open(el.dataset.device, el.dataset.entity);
      el.addEventListener('click', open);
      el.addEventListener('keydown', event => {
        if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); open(); }
      });
    }
    root.querySelector('header a')?.addEventListener('click', event => {
      event.currentTarget.href = `/sonnenstrom-settings?${new URLSearchParams({return: window.location.pathname + window.location.search + window.location.hash})}`;
    });
  }
}

class SonnenstromCardEditor extends HTMLElement {
  set hass(hass) {
    this._hass = hass;
    if (this.form) this.form.hass = hass;
  }

  setConfig(config) {
    this.config = config;
    if (!this.form) {
      this.form = document.createElement('ha-form');
      this.append(this.form);
      this.form.addEventListener('value-changed', event => {
        event.stopPropagation();
        this.dispatchEvent(new CustomEvent('config-changed', {
          detail: { config: { ...this.config, ...event.detail.value } },
          bubbles: true, composed: true,
        }));
      });
    }
    const german = this._hass?.language?.startsWith('de');
    const t = german ? labels.de : labels.en;
    const keys = ['pv', 'total', 'batteries', 'consumers'];
    this.form.hass = this._hass;
    this.form.schema = [
      { name: 'entity', required: true, selector: { entity: { domain: 'sensor' } } },
      { name: 'title', selector: { text: {} } },
      ...keys.map(key => ({ name: `show_${key}`, selector: { boolean: {} } })),
    ];
    this.form.computeLabel = ({ name }) => t[name.slice(5)] || ({
      entity: german ? 'Statusentität' : 'Status entity', title: german ? 'Titel' : 'Title',
    })[name];
    this.form.data = { ...Object.fromEntries(keys.map(key => [`show_${key}`, true])), ...config };
  }
}

if (!customElements.get('sonnenstrom-card-editor')) customElements.define('sonnenstrom-card-editor', SonnenstromCardEditor);
if (!customElements.get('sonnenstrom-card')) customElements.define('sonnenstrom-card', SonnenstromCard);
window.customCards ||= [];
if (!window.customCards.some(card => card.type === 'sonnenstrom-card')) {
  window.customCards.push({ type: 'sonnenstrom-card', name: 'Sonnenstrom', description: 'Solar, storage and consumers' });
}
