const words = {
  de: {
    dashboard:'Zurück zum Dashboard', loading:'Konfiguration wird geladen …', failed:'Konfiguration konnte nicht geladen werden.', retry:'Erneut versuchen',
    save:'Speichern', saved:'Gespeichert. Sonnenstrom wurde neu geladen: Ein ist danach aus, eine Simulation läuft weiter.', dirty:'Ungespeicherte Änderungen', discard:'Ungespeicherte Änderungen verwerfen?',
    incomplete:n => `${n} ${n === 1 ? 'Angabe fehlt' : 'Angaben fehlen'}`, duplicateEntity:id => `${id} ist mehreren Geräten zugeordnet`, duplicateName:n => `Der Name „${n}“ ist doppelt`,
    nightRange:'Nachtstrom: Beginn und Ende müssen sich unterscheiden', sameSensor:'Bezug und Einspeisung müssen verschiedene Sensoren sein',
    mode:'Modus', off:'Aus', simulation:'Simulation', on:'Ein', modeHelp:'Aus: nur beobachten. Simulation: regelt nur virtuell und zeigt, was passieren würde. Ein: steuert die Geräte.',
    source:'Netzquelle', status:'Regelstatus', missing:'Fehlt', missing_grid:'Netzmessung', missing_varta:'Hausspeicher', missing_sun:'Sonnenzeiten',
    offline:'Übersprungen', no_data:'keine aktuellen Messwerte', control_unavailable:'Steuerentität nicht verfügbar', log:'Simulierte Befehle',
    grid:'Netzmessung', gridHelp:'Pflicht. Daraus berechnet Sonnenstrom den PV-Überschuss. Der Ersatzzähler springt ein, wenn der Hauptzähler ausfällt.',
    primary:'Hauptzähler', backup:'Ersatzzähler (optional)', signed:'Ein Sensor mit Vorzeichen', separate:'Getrennte Sensoren für Bezug und Einspeisung',
    import:'Bezug', export:'Einspeisung', positive_import:'Positiver Wert bedeutet Bezug',
    varta:'Hausspeicher (nur lesen)', vartaHelp:'Pflicht, z. B. Varta. Sonnenstrom steuert ihn nicht, berücksichtigt aber seine Leistung. Nachts entladen die gesteuerten Speicher erst, wenn er leer ist.',
    pv:'PV-Anlagen', pvHelp:'Optional, nur für die Anzeige auf der Karte.',
    devices:'Gesteuerte Geräte', devicesHelp:'Die Reihenfolge ist die Ladepriorität: Das oberste Gerät bekommt den Überschuss zuerst.',
    addBattery:'Speicher hinzufügen', addConsumer:'Verbraucher hinzufügen', addPv:'PV-Anlage hinzufügen', addVarta:'Hausspeicher hinzufügen',
    battery:'Speicher', consumer:'Verbraucher', remove:'Entfernen', up:'Nach oben', down:'Nach unten', newItem:'Neues Gerät',
    night:'Nachtstrom', nightEnabled:'Gesteuerte Speicher dürfen nachts den Hausverbrauch decken', solarWindow:'Sonnenuntergang bis Sonnenaufgang', fixedWindow:'Feste Uhrzeiten',
    start:'Beginn', end:'Ende', varta_limit:'Erst wenn der Hausspeicher höchstens so viel hat (%)', nightHelp:'Es entlädt immer nur ein Speicher, die Reihenfolge wechselt jede Nacht.',
    fixed:'Feste Werte', fixedHelp:'Bewährte Grundeinstellungen, nicht änderbar.',
    margin:'PV-Leistungsreserve', min_power:'Minimale Lade- und Entladeleistung', max_power:'Höchste Lade- und Entladeleistung eines Speichers', step:'Schrittweite der Speicherleistung', battery_delay:'Startverzögerung Speicher',
    consumer_delay:'Startverzögerung Verbraucher (Start, sobald der Überschuss die Geräteleistung erreicht)', primary_age:'Hauptzähler gilt als ausgefallen nach', backup_age:'Ersatzzähler gilt als ausgefallen nach', device_age:'Gerät gilt als offline, wenn keiner seiner Sensoren gemeldet hat seit',
    device:'Gerät', chooseDevice:'— Gerät wählen —', noDevice:'Ohne Gerät (Entitäten frei wählen)', choose:'— wählen —', thisDevice:'Dieses Gerät', otherEntities:'Andere Entitäten', more:'Weitere Angaben (optional)',
    name:'Name', soc:'Ladestand', power:'Leistung', power_positive_in:'Positiver Wert bedeutet Laden', setpoint:'Sollwert, den Sonnenstrom schreibt',
    setpointHelp:'Z. B. die Leistung von Schedule 1 beim Marstek. 0 W bedeutet Stopp.', positive_charge:'Ein positiver Sollwert bedeutet', charge:'Laden', discharge:'Entladen',
    switch:'Schalter', switchHelp:'Nur nötig, wenn der Speicher zusätzlich ein- und ausgeschaltet werden muss.', capacity:'Kapazität (kWh)', minimum_soc:'Mindest-Ladestand (%)',
    control_interval:'Regelintervall (s)', intervalHelp:'So oft ändert Sonnenstrom die Leistung höchstens. Stoppen geschieht sofort.',
    max_charge:'Max. Ladeleistung (W)', max_discharge:'Max. Entladeleistung (W)', night_enabled:'Darf nachts entladen', daily:'Energie heute', remaining:'Restzeit',
    last_fetch:'Zeitpunkt des letzten erfolgreichen Abrufs', lastFetchHelp:'Nur für Werte aus einer heruntergeladenen Datei: dann zählt dieser Zeitstempel statt der Sensoren.',
    fixed_w:'Leistung im Betrieb (W)', kwp:'Installierte Leistung (kWp)',
    now:'Jetzt', charging:'lädt', discharging:'entlädt', idle:'Leerlauf', importing:'Bezug', exporting:'Einspeisung',
    minutes:n => `${n} min`, seconds:n => `${n} s`,
  },
  en: {
    dashboard:'Back to dashboard', loading:'Loading configuration…', failed:'Could not load configuration.', retry:'Retry',
    save:'Save', saved:'Saved. Sonnenstrom was reloaded: On is switched off, a running simulation continues.', dirty:'Unsaved changes', discard:'Discard unsaved changes?',
    incomplete:n => `${n} ${n === 1 ? 'field is' : 'fields are'} missing`, duplicateEntity:id => `${id} is assigned to more than one device`, duplicateName:n => `The name “${n}” is used twice`,
    nightRange:'Nighttime: start and end must differ', sameSensor:'Import and export must be different sensors',
    mode:'Mode', off:'Off', simulation:'Simulation', on:'On', modeHelp:'Off: observe only. Simulation: regulates virtually and shows what would happen. On: controls the devices.',
    source:'Grid source', status:'Regulation status', missing:'Missing', missing_grid:'grid meter', missing_varta:'home battery', missing_sun:'sun times',
    offline:'Skipped', no_data:'no current readings', control_unavailable:'control entity unavailable', log:'Simulated commands',
    grid:'Grid meter', gridHelp:'Required. Sonnenstrom calculates the PV surplus from it. The backup meter takes over when the main meter fails.',
    primary:'Main meter', backup:'Backup meter (optional)', signed:'One signed sensor', separate:'Separate import and export sensors',
    import:'Import', export:'Export', positive_import:'Positive value means import',
    varta:'Home battery (read only)', vartaHelp:'Required, e.g. Varta. Sonnenstrom does not control it but accounts for its power. At night, controlled batteries only discharge once it is empty.',
    pv:'Solar PV', pvHelp:'Optional, only shown on the card.',
    devices:'Controlled devices', devicesHelp:'The order is the charging priority: the top device gets the surplus first.',
    addBattery:'Add battery', addConsumer:'Add consumer', addPv:'Add PV system', addVarta:'Add home battery',
    battery:'Battery', consumer:'Consumer', remove:'Remove', up:'Move up', down:'Move down', newItem:'New device',
    night:'Nighttime', nightEnabled:'Controlled batteries may cover the house load at night', solarWindow:'Sunset to sunrise', fixedWindow:'Fixed times',
    start:'Start', end:'End', varta_limit:'Only when the home battery is at or below (%)', nightHelp:'Only one battery discharges at a time; the order rotates every night.',
    fixed:'Fixed values', fixedHelp:'Proven baseline settings, not editable.',
    margin:'PV power margin', min_power:'Minimum charge and discharge power', max_power:'Maximum charge and discharge power of a battery', step:'Battery power step', battery_delay:'Battery start delay',
    consumer_delay:'Consumer start delay (starts once the surplus reaches its power)', primary_age:'Main meter counts as failed after', backup_age:'Backup meter counts as failed after', device_age:'A device counts as offline when none of its sensors reported for',
    device:'Device', chooseDevice:'— choose device —', noDevice:'No device (choose entities freely)', choose:'— choose —', thisDevice:'This device', otherEntities:'Other entities', more:'More (optional)',
    name:'Name', soc:'State of charge', power:'Power', power_positive_in:'Positive value means charging', setpoint:'Setpoint written by Sonnenstrom',
    setpointHelp:'E.g. the Schedule 1 power of a Marstek. 0 W means stop.', positive_charge:'A positive setpoint means', charge:'Charging', discharge:'Discharging',
    switch:'Switch', switchHelp:'Only needed if the battery must additionally be switched on and off.', capacity:'Capacity (kWh)', minimum_soc:'Minimum state of charge (%)',
    control_interval:'Control interval (s)', intervalHelp:'Sonnenstrom changes the power at most this often. Stopping is immediate.',
    max_charge:'Max. charge power (W)', max_discharge:'Max. discharge power (W)', night_enabled:'May discharge at night', daily:'Energy today', remaining:'Remaining time',
    last_fetch:'Time of last successful fetch', lastFetchHelp:'Only for values from a downloaded file: this timestamp is then used instead of the sensors.',
    fixed_w:'Power when running (W)', kwp:'Installed capacity (kWp)',
    now:'Now', charging:'charging', discharging:'discharging', idle:'idle', importing:'importing', exporting:'exporting',
    minutes:n => `${n} min`, seconds:n => `${n} s`,
  },
};

const sensor = (units, deviceClass) => ({domains:['sensor'], units, deviceClass});
const ROLES = {
  power: sensor(['W', 'kW']), soc: sensor(['%']), energy: sensor(['kWh', 'Wh']), duration: sensor(['h', 'min', 's']),
  timestamp: sensor(null, 'timestamp'), setpoint: {domains:['number', 'input_number']}, switch: {domains:['switch']},
};
const battery = [
  {key:'soc', role:'soc'}, {key:'power', role:'power', sign:'power_positive_in'},
  {key:'capacity', type:'number', min:.01, max:1000, step:.01}, {key:'minimum_soc', type:'number', min:0, max:99, step:1},
];
const SPECS = {
  varta: [...battery, {key:'remaining', role:'duration', optional:true}, {key:'last_fetch', role:'timestamp', optional:true, help:'lastFetchHelp'}],
  profiles: [
    ...battery.slice(0, 2), {key:'setpoint', role:'setpoint', help:'setpointHelp'}, {key:'positive_charge', type:'direction'}, ...battery.slice(2),
    {key:'max_charge', type:'number', min:100, max:2500, step:50}, {key:'max_discharge', type:'number', min:100, max:2500, step:50},
    {key:'control_interval', type:'number', min:10, max:300, step:5, help:'intervalHelp'}, {key:'night_enabled', type:'bool'},
    {key:'switch', role:'switch', optional:true, help:'switchHelp'}, {key:'daily', role:'energy', optional:true}, {key:'remaining', role:'duration', optional:true},
  ],
  chargers: [{key:'switch', role:'switch'}, {key:'power', role:'power'}, {key:'fixed_w', type:'number', min:100, max:100000, step:10}, {key:'daily', role:'energy', optional:true}],
  pv: [{key:'power', role:'power'}, {key:'kwp', type:'number', min:.001, max:1000, step:.01}, {key:'daily', role:'energy', optional:true}],
};
// The role that identifies a suitable device in the device picker.
const DEVICE_ROLE = {varta:'soc', profiles:'setpoint', chargers:'switch', pv:'power'};
const POWER_UNITS = {W:1, kW:1000};
const STYLE = `
  :host{display:block;color:var(--primary-text-color)} main{max-width:860px;margin:auto;padding:16px 16px 96px}
  h1{margin:8px 0 16px} h2{margin:0 0 4px;font-size:1.2rem} h3{font-size:1rem;margin:12px 0 4px} p{color:var(--secondary-text-color);margin:4px 0 12px}
  button{font:inherit;border:0;border-radius:8px;padding:8px 0;margin-right:16px;background:transparent;color:var(--primary-color);cursor:pointer} button:disabled{opacity:.5;cursor:default}
  .primary,.modes button{padding:8px 14px;margin-right:0}
  .primary,.modes button[aria-current=true]{background:var(--primary-color);color:var(--text-primary-color,#fff)} .modes{display:flex;gap:6px;flex-wrap:wrap} .modes button{border:1px solid var(--primary-color)}
  section{padding:16px;margin:0 0 16px;border:1px solid var(--divider-color);border-radius:12px;background:var(--card-background-color)}
  details{border-top:1px solid var(--divider-color)} details:first-of-type{border-top:0} summary{display:flex;align-items:center;gap:8px;padding:10px 0;cursor:pointer;list-style:none} summary::-webkit-details-marker{display:none}
  summary{flex-wrap:wrap}
  summary::before{content:'';flex:0 0 auto;width:6px;height:6px;margin:0 6px 0 2px;border-right:2px solid currentColor;border-bottom:2px solid currentColor;transform:rotate(-45deg);transition:transform .15s}
  details[open]>summary::before{transform:rotate(45deg)} summary strong{flex:1;min-width:0;overflow-wrap:anywhere}
  .kind{font-size:12px;color:var(--secondary-text-color)} summary button{padding:4px 8px;margin:0}
  .badge{font-size:12px;color:var(--error-color)} summary .badge{order:10;flex-basis:100%;padding-left:22px} summary .badge:empty{display:none}
  .fields{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(240px,100%),1fr));gap:12px;margin:4px 0 12px} .field{display:grid;gap:4px;min-width:0;align-content:start} label{display:grid;gap:4px;min-width:0}
  label.check{display:flex;align-items:center;gap:8px} small{color:var(--secondary-text-color)} .live{color:var(--primary-color)}
  input,select{box-sizing:border-box;max-width:100%;min-width:0;font:inherit;padding:0 10px;color:var(--primary-text-color);background-color:var(--secondary-background-color);border:1px solid var(--divider-color);border-radius:6px}
  input:not([type=checkbox]):not([type=radio]),select{height:40px;margin:0}
  /* Native dropdowns differ in height between browsers (notably Safari), so draw them like the text fields. */
  select{appearance:none;-webkit-appearance:none;padding-right:32px;text-overflow:ellipsis;background-repeat:no-repeat;background-position:right 12px center;background-size:10px 6px;
    background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 10 6'%3E%3Cpath d='M1 1l4 4 4-4' fill='none' stroke='%23999' stroke-width='1.5'/%3E%3C/svg%3E")}
  input:focus,select:focus{outline:2px solid var(--primary-color);outline-offset:-1px}
  input[type=checkbox],input[type=radio]{accent-color:var(--primary-color);margin:0;width:16px;height:16px}
  .fields>label.check{align-self:start;margin-top:33px}
  section>label.check,section>.radios{margin:12px 0} .radios{display:flex;gap:16px;flex-wrap:wrap} .radios label{display:flex;gap:6px;align-items:center}
  .actions{display:flex;gap:6px;flex-wrap:wrap} .notes{color:var(--warning-color);padding-left:18px} .log ul{margin:0;padding-left:18px;color:var(--secondary-text-color)}
  dl{display:grid;grid-template-columns:1fr auto;gap:6px 16px;margin:0} dd{margin:0;font-weight:600;text-align:right}
  footer{position:fixed;left:0;right:0;bottom:0;display:flex;align-items:center;justify-content:flex-end;gap:12px;padding:12px 16px;background:var(--card-background-color);border-top:1px solid var(--divider-color)}
  [role=alert]{color:var(--error-color)} .remove{color:var(--error-color)}`;

class SonnenstromSettings extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({mode:'open'});
    this.open = new WeakSet();
    this.deviceChoice = new WeakMap();
    this.badges = new Map();
    this.grid = {};
  }

  set hass(hass) {
    this._hass = hass;
    if (!hass.user?.is_admin) return;
    if (!this._requested) this.load();
    else { this.updateStatus(); this.updateLive(); }
  }

  async load() {
    this._requested = true;
    this.loading = true;
    this.error = '';
    this.language = this._hass.language?.startsWith('de') ? 'de' : 'en';
    this.t = words[this.language];
    this.render();
    try {
      const result = await this._hass.callWS({type:'sonnenstrom/settings/get'});
      this.fixed = result.fixed;
      for (const spec of SPECS.profiles) if (spec.key.startsWith('max_')) Object.assign(spec, {min: this.fixed.min_power, max: this.fixed.max_power});
      this.statusEntity = result.status_entity;
      this.modeEntity = result.mode_entity;
      this.reset(result.options);
    } catch (error) {
      this.error = error.message || this.t.failed;
    } finally {
      this.loading = false;
      this.render();
    }
  }

  reset(options) {
    this.original = options;
    const draft = structuredClone(options);
    for (const key of ['pv', 'profiles', 'chargers']) draft[key] ||= [];
    for (const item of draft.profiles) item.control_interval ??= this.fixed.default_interval;
    draft.grid ||= {};
    draft.night = {enabled:true, solar:true, start:'18:00:00', end:'06:00:00', varta_limit:5, ...draft.night};
    this.draft = draft;
    this.baseline = JSON.stringify(draft);
    this.grid = {};
    for (const prefix of ['primary', 'backup']) this.grid[prefix] = {separate: Boolean(draft.grid?.[`${prefix}_in`] || draft.grid?.[`${prefix}_out`])};
  }

  get dirty() { return JSON.stringify(this.draft) !== this.baseline; }

  // ---- DOM helpers
  el(tag, text, parent, className) {
    const el = document.createElement(tag);
    if (text !== undefined && text !== null) el.textContent = text;
    if (className) el.className = className;
    if (parent) parent.append(el);
    return el;
  }

  button(parent, text, action, {disabled = false, className, title} = {}) {
    const el = this.el('button', text, parent, className);
    el.type = 'button';
    el.disabled = disabled;
    if (title) el.title = el.ariaLabel = title;
    el.addEventListener('click', event => { event.preventDefault(); event.stopPropagation(); action(); });
    return el;
  }

  // A field is a wrapper holding the label (text + control) followed by hints and related checkboxes.
  field(parent, label, tag = 'label') {
    const wrap = this.el('div', undefined, parent, 'field');
    const row = this.el(tag, undefined, wrap);
    this.el('span', label, row);
    return {row, wrap, help: text => text && this.el('small', text, wrap)};
  }

  // ---- Home Assistant data
  state(id) { return this._hass.states[id]; }

  matches(id, role) {
    const state = this.state(id);
    const spec = ROLES[role];
    if (!state || !spec.domains.includes(id.split('.')[0])) return false;
    if (spec.units && !spec.units.includes(state.attributes.unit_of_measurement)) return false;
    return !spec.deviceClass || state.attributes.device_class === spec.deviceClass;
  }

  deviceName(id) {
    const device = this._hass.devices?.[id];
    return device ? device.name_by_user || device.name || id : '';
  }

  deviceEntities(id) {
    return Object.values(this._hass.entities || {}).filter(entry => entry.device_id === id).map(entry => entry.entity_id);
  }

  devicesFor(role) {
    const ids = new Set(Object.values(this._hass.entities || {})
      .filter(entry => entry.device_id && this.matches(entry.entity_id, role)).map(entry => entry.device_id));
    return [...ids].filter(id => this._hass.devices?.[id]).sort((a, b) => this.deviceName(a).localeCompare(this.deviceName(b)));
  }

  formatState(id) {
    const state = this.state(id);
    if (!state) return '—';
    const unit = state.attributes.unit_of_measurement;
    return unit ? `${state.state} ${unit}` : state.state;
  }

  entityLabel(id, device) {
    let name = this.state(id)?.attributes.friendly_name || id;
    const prefix = this.deviceName(device);
    if (prefix && name.startsWith(`${prefix} `)) name = name.slice(prefix.length + 1);
    return `${name} · ${this.formatState(id)}`;
  }

  watts(id) {
    const state = this.state(id);
    const factor = POWER_UNITS[state?.attributes.unit_of_measurement];
    const value = Number.parseFloat(state?.state);
    return factor && Number.isFinite(value) ? value * factor : null;
  }

  used(id, except) {
    const items = [this.draft.varta, ...this.draft.pv, ...this.draft.profiles, ...this.draft.chargers].filter(item => item && item !== except);
    return items.some(item => Object.values(item).includes(id)) || Object.values(this.draft.grid || {}).includes(id);
  }

  // ---- Validation and cleanup
  missing(group, item) {
    const result = item.name?.trim() ? [] : [this.t.name];
    for (const spec of SPECS[group]) {
      const value = item[spec.key];
      if (value === undefined || value === '' || Number.isNaN(value)) {
        if (!spec.optional) result.push(this.t[spec.key]);
      } else if (spec.type === 'number' && (value < spec.min || value > spec.max)) result.push(`${this.t[spec.key]} (${spec.min}–${spec.max})`);
    }
    return result;
  }

  gridMissing(prefix) {
    const grid = this.draft.grid || {};
    const keys = this.grid[prefix].separate ? [`${prefix}_in`, `${prefix}_out`] : [prefix];
    const backupSet = ['backup', 'backup_in', 'backup_out'].some(key => grid[key]);
    if (!keys.some(key => grid[key]) && (prefix === 'backup' || (!this.grid[prefix].device && !backupSet))) return [];
    const result = keys.filter(key => !grid[key]).map(key => key.endsWith('_in') ? this.t.import : key.endsWith('_out') ? this.t.export : this.t.power);
    if (this.grid[prefix].separate && grid[`${prefix}_in`] && grid[`${prefix}_in`] === grid[`${prefix}_out`]) result.push(this.t.sameSensor);
    return result;
  }

  // Rules spanning several devices, mirrored from the backend validation.
  issues() {
    const result = [];
    const items = ['pv', 'profiles', 'chargers'].flatMap(group => this.draft[group]);
    const entities = new Map();
    for (const item of items) {
      for (const id of new Set(['power', 'daily', 'soc', 'setpoint', 'switch'].map(key => item[key]).filter(Boolean))) {
        entities.set(id, (entities.get(id) || 0) + 1);
      }
    }
    for (const [id, count] of entities) if (count > 1) result.push(this.t.duplicateEntity(id));
    const names = items.map(item => item.name?.trim()).filter(Boolean);
    for (const name of new Set(names.filter((name, index) => names.indexOf(name) !== index))) result.push(this.t.duplicateName(name));
    const night = this.draft.night;
    if (night.enabled && !night.solar && night.start === night.end) result.push(this.t.nightRange);
    if (!(night.varta_limit >= 0 && night.varta_limit <= 99)) result.push(`${this.t.night}: ${this.t.varta_limit} (0–99)`);
    return result;
  }

  problems() {
    let count = this.gridMissing('primary').length + this.gridMissing('backup').length + this.issues().length;
    if (this.draft.varta) count += this.missing('varta', this.draft.varta).length;
    for (const group of ['pv', 'profiles', 'chargers']) for (const item of this.draft[group]) count += this.missing(group, item).length;
    return count;
  }

  cleaned() {
    const options = structuredClone(this.draft);
    const prune = item => { for (const [key, value] of Object.entries(item)) if (value === '' || value === null || value === undefined || Number.isNaN(value)) delete item[key]; };
    const grid = options.grid || {};
    for (const prefix of ['primary', 'backup']) {
      for (const key of this.grid[prefix].separate ? [prefix] : [`${prefix}_in`, `${prefix}_out`]) delete grid[key];
      if (![prefix, `${prefix}_in`, `${prefix}_out`].some(key => grid[key])) delete grid[`${prefix}_positive_in`];
    }
    prune(grid);
    if (Object.keys(grid).length) options.grid = grid; else delete options.grid;
    if (options.varta) prune(options.varta);
    for (const group of ['pv', 'profiles', 'chargers']) options[group].forEach(prune);
    prune(options.night);
    return options;
  }

  // ---- Status
  updateStatus() {
    const el = this.shadowRoot.querySelector('.status');
    if (!el) return;
    const data = this._hass.states[this.statusEntity]?.attributes;
    const mode = this._hass.states[this.modeEntity]?.state ?? data?.mode;
    for (const button of this.shadowRoot.querySelectorAll('.modes button')) button.setAttribute('aria-current', String(button.dataset.mode === mode));
    el.textContent = `${this.t.source}: ${data?.source ?? '—'} · ${this.t.status}: ${data?.status ?? '—'}`;
    const notes = this.shadowRoot.querySelector('.notes');
    notes.replaceChildren();
    if (data?.missing?.length) this.el('li', `${this.t.missing}: ${data.missing.map(key => this.t[`missing_${key}`] || key).join(', ')}`, notes);
    for (const item of data?.skipped || []) this.el('li', `${this.t.offline}: ${item.name} – ${this.t[item.reason] || item.reason}`, notes);
    const log = this.shadowRoot.querySelector('.log');
    log.replaceChildren();
    if (mode === 'simulation' && data?.simulation?.length) {
      this.el('h3', this.t.log, log);
      const list = this.el('ul', undefined, log);
      for (const entry of data.simulation) this.el('li', `${new Date(entry.time).toLocaleTimeString(this.language)} · ${entry.device} → ${entry.watts} W`, list);
    }
  }

  updateLive() {
    for (const el of this.shadowRoot.querySelectorAll('[data-entity]')) {
      const {entity, kind, positive} = el.dataset;
      if (!kind) { el.textContent = this.formatState(entity); continue; }
      const value = this.watts(entity);
      if (value === null) { el.textContent = `${this.t.now}: —`; continue; }
      const signed = positive === 'true' ? value : -value;
      const [up, down] = kind === 'grid' ? [this.t.importing, this.t.exporting] : [this.t.charging, this.t.discharging];
      el.textContent = `${this.t.now}: ${Math.abs(signed) < 10 && kind !== 'grid' ? this.t.idle : `${signed >= 0 ? up : down} ${Math.round(Math.abs(signed))} W`}`;
    }
  }

  updateFooter() {
    const problems = this.problems();
    const save = this.shadowRoot.querySelector('footer .primary');
    if (save) save.disabled = !this.dirty || this.saving || problems > 0;
    const hint = this.shadowRoot.querySelector('footer .hint');
    const issues = this.issues();
    if (hint) hint.textContent = issues.length ? issues.join(' · ') : problems ? this.t.incomplete(problems) : this.notice || (this.dirty ? this.t.dirty : '');
    for (const [badge, compute] of this.badges) {
      const missing = compute();
      badge.textContent = missing.length ? `${this.t.missing}: ${missing.join(', ')}` : '';
    }
  }

  changed(rerender = false) {
    this.notice = '';
    if (rerender) this.render(); else this.updateFooter();
  }

  async setMode(option) {
    this.error = '';
    try {
      await this._hass.callService('select', 'select_option', {entity_id: this.modeEntity, option});
    } catch (error) {
      this.error = error.message || String(error);
      this.render();
    }
  }

  // ---- Inputs
  entitySelect(parent, item, key, role, device, label, help) {
    const {row, wrap, help: addHelp} = this.field(parent, label);
    const select = this.el('select', undefined, row);
    select.append(new Option(this.t.choose, ''));
    const own = device ? this.deviceEntities(device).filter(id => this.matches(id, role)).sort() : [];
    const others = Object.keys(this._hass.states).filter(id => this.matches(id, role) && !own.includes(id)).sort();
    for (const [title, ids] of [[this.t.thisDevice, own], [device ? this.t.otherEntities : null, others]]) {
      if (!ids.length) continue;
      const group = title ? this.el('optgroup', undefined, select) : select;
      if (title) group.label = title;
      for (const id of ids) group.append(new Option(this.entityLabel(id, device), id));
    }
    if (item[key] && !own.includes(item[key]) && !others.includes(item[key])) select.append(new Option(item[key], item[key]));
    select.value = item[key] ?? '';
    select.addEventListener('change', () => {
      if (select.value) item[key] = select.value; else delete item[key];
      this.changed(true);
    });
    addHelp(help);
    return wrap;
  }

  numberInput(parent, item, spec) {
    const {row, help} = this.field(parent, this.t[spec.key]);
    const input = this.el('input', undefined, row);
    Object.assign(input, {type:'number', min:spec.min, max:spec.max, step:spec.step, value:item[spec.key] ?? ''});
    input.addEventListener('input', () => {
      if (input.value === '') delete item[spec.key]; else item[spec.key] = input.valueAsNumber;
      this.changed();
    });
    help(spec.help && this.t[spec.help]);
  }

  checkbox(parent, item, key, label, defaultValue = true) {
    const row = this.el('label', undefined, parent, 'check');
    const input = this.el('input', undefined, row);
    input.type = 'checkbox';
    input.checked = item[key] ?? defaultValue;
    this.el('span', label, row);
    input.addEventListener('change', () => { item[key] = input.checked; this.changed(true); });
    return row;
  }

  radios(parent, name, options, value, onChange, label) {
    const box = this.el('div', undefined, parent, 'radios');
    box.setAttribute('role', 'radiogroup');
    if (label) box.ariaLabel = label;
    for (const [optionValue, label] of options) {
      const row = this.el('label', undefined, box);
      const input = this.el('input', undefined, row);
      Object.assign(input, {type:'radio', name, checked: value === optionValue});
      this.el('span', label, row);
      input.addEventListener('change', () => onChange(optionValue));
    }
    return box;
  }

  live(parent, entity, kind, positive) {
    if (!entity) return;
    const el = this.el('small', '', parent, 'live');
    Object.assign(el.dataset, {entity, ...(kind ? {kind, positive: String(positive)} : {})});
  }

  devicePicker(parent, role, device, onChange) {
    const {row} = this.field(parent, this.t.device);
    const select = this.el('select', undefined, row);
    select.append(new Option(this.t.chooseDevice, ''));
    for (const id of this.devicesFor(role)) {
      const info = this._hass.devices[id];
      select.append(new Option([this.deviceName(id), info.manufacturer, info.model].filter(Boolean).join(' · '), id));
    }
    select.append(new Option(this.t.noDevice, '*'));
    select.value = device ?? '';
    select.addEventListener('change', () => onChange(select.value));
  }

  // ---- Device editors
  deviceOf(item, specs) {
    if (this.deviceChoice.has(item)) return this.deviceChoice.get(item);
    const entities = specs.filter(spec => spec.role && item[spec.key]).map(spec => item[spec.key]);
    if (!entities.length) return '';
    return entities.map(id => this._hass.entities?.[id]?.device_id).find(Boolean) || '*';
  }

  chooseDevice(item, specs, device) {
    this.deviceChoice.set(item, device);
    for (const spec of specs) if (spec.role) delete item[spec.key];
    if (device && device !== '*') {
      const entities = this.deviceEntities(device);
      // An optional switch is never guessed: switching the wrong entity off would not stop the battery.
      for (const spec of specs.filter(spec => spec.role && !(spec.optional && spec.role === 'switch'))) {
        // Only pick when the device has exactly one suitable entity; entities already in use still count.
        let candidates = entities.filter(id => this.matches(id, spec.role));
        if (candidates.length > 1 && spec.role === 'soc') candidates = candidates.filter(id => this.state(id).attributes.device_class === 'battery');
        if (candidates.length === 1 && !this.used(candidates[0], item)) item[spec.key] = candidates[0];
      }
      if (!item.name) item.name = this.deviceName(device);
    }
    this.changed(true);
  }

  specInput(parent, item, spec, device) {
    if (spec.role) {
      const row = this.entitySelect(parent, item, spec.key, spec.role, device === '*' ? null : device, this.t[spec.key], spec.help && this.t[spec.help]);
      if (spec.sign && item[spec.key]) {
        this.checkbox(row, item, spec.sign, this.t[spec.sign]);
        this.live(row, item[spec.key], 'battery', item[spec.sign] ?? true);
      }
    } else if (spec.type === 'number') this.numberInput(parent, item, spec);
    else if (spec.type === 'bool') this.checkbox(parent, item, spec.key, this.t[spec.key]);
    else if (spec.type === 'direction') {
      const {wrap} = this.field(parent, this.t.positive_charge, 'div');
      this.radios(wrap, `direction-${Math.random()}`, [[true, this.t.charge], [false, this.t.discharge]], item.positive_charge,
        value => { item.positive_charge = value; this.changed(); }, this.t.positive_charge);
    }
  }

  editor(parent, group, item, {kind, actions, onRemove}) {
    const specs = SPECS[group];
    const details = this.el('details', undefined, parent);
    details.open = this.open.has(item);
    details.addEventListener('toggle', () => details.open ? this.open.add(item) : this.open.delete(item));
    const summary = this.el('summary', undefined, details);
    this.el('strong', item.name || this.t.newItem, summary);
    if (kind) this.el('span', kind, summary, 'kind');
    const badge = this.el('span', '', summary, 'badge');
    this.badges.set(badge, () => this.missing(group, item));
    if (item.power) this.live(summary, item.power);
    actions?.(summary);

    const device = this.deviceOf(item, specs);
    const top = this.el('div', undefined, details, 'fields');
    const {row: nameRow} = this.field(top, this.t.name);
    const name = this.el('input', undefined, nameRow);
    name.value = item.name ?? '';
    name.addEventListener('input', () => { item.name = name.value; summary.querySelector('strong').textContent = name.value || this.t.newItem; this.changed(); });
    this.devicePicker(top, DEVICE_ROLE[group], device, value => this.chooseDevice(item, specs, value));
    if (device) {
      const required = this.el('div', undefined, details, 'fields');
      for (const spec of specs.filter(spec => !spec.optional)) this.specInput(required, item, spec, device);
      const optional = specs.filter(spec => spec.optional);
      if (optional.length) {
        const more = this.el('details', undefined, details);
        more.open = optional.some(spec => item[spec.key]);
        this.el('summary', this.t.more, more);
        const fields = this.el('div', undefined, more, 'fields');
        for (const spec of optional) this.specInput(fields, item, spec, device);
      }
    }
    this.button(details, this.t.remove, onRemove, {className:'remove'});
  }

  gridSource(parent, prefix) {
    const grid = this.draft.grid ||= {};
    const state = this.grid[prefix];
    const keys = [prefix, `${prefix}_in`, `${prefix}_out`];
    if (state.device === undefined) {
      const entity = keys.map(key => grid[key]).find(Boolean);
      state.device = entity ? this._hass.entities?.[entity]?.device_id || '*' : '';
    }
    this.el('h3', this.t[prefix], parent);
    const badge = this.el('small', '', parent, 'badge');
    this.badges.set(badge, () => this.gridMissing(prefix));
    const top = this.el('div', undefined, parent, 'fields');
    this.devicePicker(top, 'power', state.device, value => {
      state.device = value;
      for (const key of keys) delete grid[key];
      const own = value && value !== '*' ? this.deviceEntities(value).filter(id => this.matches(id, 'power')) : [];
      if (own.length === 1 && !state.separate) grid[prefix] = own[0];
      this.changed(true);
    });
    if (!state.device) return;
    this.radios(parent, `grid-${prefix}`, [[false, this.t.signed], [true, this.t.separate]], state.separate,
      value => { state.separate = value; this.changed(true); });
    const fields = this.el('div', undefined, parent, 'fields');
    const device = state.device === '*' ? null : state.device;
    if (state.separate) {
      for (const [key, label] of [[`${prefix}_in`, this.t.import], [`${prefix}_out`, this.t.export]]) {
        const row = this.entitySelect(fields, grid, key, 'power', device, label);
        this.live(row, grid[key]);
      }
    } else {
      const row = this.entitySelect(fields, grid, prefix, 'power', device, this.t.power);
      if (grid[prefix]) {
        this.checkbox(row, grid, `${prefix}_positive_in`, this.t.positive_import);
        this.live(row, grid[prefix], 'grid', grid[`${prefix}_positive_in`] ?? true);
      }
    }
  }

  // ---- Sections
  modeSection(main) {
    const section = this.el('section', undefined, main);
    this.el('h2', this.t.mode, section);
    const modes = this.el('div', undefined, section, 'modes');
    for (const option of ['off', 'simulation', 'on']) this.button(modes, this.t[option], () => this.setMode(option), {disabled: !this.modeEntity}).dataset.mode = option;
    this.el('p', this.t.modeHelp, section);
    this.el('p', '', section, 'status');
    this.el('ul', undefined, section, 'notes');
    this.el('div', undefined, section, 'log');
  }

  gridSection(main) {
    const section = this.el('section', undefined, main);
    this.el('h2', this.t.grid, section);
    this.el('p', this.t.gridHelp, section);
    this.gridSource(section, 'primary');
    this.gridSource(section, 'backup');
  }

  vartaSection(main) {
    const section = this.el('section', undefined, main);
    this.el('h2', this.t.varta, section);
    this.el('p', this.t.vartaHelp, section);
    if (this.draft.varta) {
      this.editor(section, 'varta', this.draft.varta, {onRemove: () => { delete this.draft.varta; this.changed(true); }});
    } else {
      this.button(section, `+ ${this.t.addVarta}`, () => {
        this.draft.varta = {name:'', power_positive_in:true};
        this.open.add(this.draft.varta);
        this.changed(true);
      });
    }
  }

  pvSection(main) {
    const section = this.el('section', undefined, main);
    this.el('h2', this.t.pv, section);
    this.el('p', this.t.pvHelp, section);
    this.draft.pv.forEach((item, index) => this.editor(section, 'pv', item, {
      onRemove: () => { this.draft.pv.splice(index, 1); this.changed(true); },
    }));
    this.button(section, `+ ${this.t.addPv}`, () => this.add('pv', {name:''}));
  }

  devicesSection(main) {
    const section = this.el('section', undefined, main);
    this.el('h2', this.t.devices, section);
    this.el('p', this.t.devicesHelp, section);
    const order = this.order();
    order.forEach(({group, item}, position) => this.editor(section, group, item, {
      kind: group === 'profiles' ? this.t.battery : this.t.consumer,
      actions: summary => {
        this.button(summary, '↑', () => this.move(order, position, position - 1), {disabled: position === 0, title: this.t.up});
        this.button(summary, '↓', () => this.move(order, position, position + 1), {disabled: position === order.length - 1, title: this.t.down});
      },
      onRemove: () => { this.draft[group].splice(this.draft[group].indexOf(item), 1); this.renumber(); this.changed(true); },
    }));
    const actions = this.el('div', undefined, section, 'actions');
    this.button(actions, `+ ${this.t.addBattery}`, () => this.add('profiles', {
      name:'', power_positive_in:true, max_charge:this.fixed.default_max, max_discharge:this.fixed.default_max, control_interval:this.fixed.default_interval, night_enabled:true,
    }));
    this.button(actions, `+ ${this.t.addConsumer}`, () => this.add('chargers', {name:''}));
  }

  nightSection(main) {
    const night = this.draft.night;
    const section = this.el('section', undefined, main);
    this.el('h2', this.t.night, section);
    this.el('p', this.t.nightHelp, section);
    this.checkbox(section, night, 'enabled', this.t.nightEnabled);
    if (!night.enabled) return;
    this.radios(section, 'night-window', [[true, this.t.solarWindow], [false, this.t.fixedWindow]], night.solar,
      value => { night.solar = value; this.changed(true); });
    const fields = this.el('div', undefined, section, 'fields');
    if (!night.solar) {
      for (const key of ['start', 'end']) {
        const {row} = this.field(fields, this.t[key]);
        const input = this.el('input', undefined, row);
        Object.assign(input, {type:'time', value: night[key].slice(0, 5)});
        input.addEventListener('input', () => { night[key] = input.value ? `${input.value}:00` : ''; this.changed(); });
      }
    }
    this.numberInput(fields, night, {key:'varta_limit', min:0, max:99, step:1});
  }

  fixedSection(main) {
    const section = this.el('section', undefined, main);
    this.el('h2', this.t.fixed, section);
    this.el('p', this.t.fixedHelp, section);
    const list = this.el('dl', undefined, section);
    const f = this.fixed;
    for (const [key, value] of [
      ['margin', `${f.margin} W`], ['min_power', `${f.min_power} W`], ['max_power', `${f.max_power} W`], ['step', `${f.step} W`],
      ['battery_delay', this.t.minutes(f.battery_delay / 60)], ['consumer_delay', this.t.minutes(f.consumer_delay / 60)],
      ['primary_age', this.t.seconds(f.primary_age)], ['backup_age', this.t.seconds(f.backup_age)], ['device_age', this.t.minutes(f.device_age / 60)],
    ]) {
      this.el('dt', this.t[key], list);
      this.el('dd', value, list);
    }
  }

  order() {
    return ['profiles', 'chargers'].flatMap(group => this.draft[group].map((item, index) => ({group, item, index})))
      .sort((a, b) => (a.item.priority ?? 1) - (b.item.priority ?? 1));
  }

  move(order, position, target) {
    [order[position], order[target]] = [order[target], order[position]];
    order.forEach(({item}, index) => { item.priority = index + 1; });
    this.changed(true);
  }

  renumber() { this.order().forEach(({item}, index) => { item.priority = index + 1; }); }

  add(group, item) {
    if (group !== 'pv') item.priority = Infinity;
    this.draft[group].push(item);
    if (group !== 'pv') this.renumber();
    this.open.add(item);
    this.changed(true);
  }

  navigateBack() {
    if (this.dirty && !window.confirm(this.t.discard)) return;
    const path = new URL(window.location.href).searchParams.get('return');
    const destination = new URL(path?.startsWith('/') && !/[\\\u0000-\u0020]/.test(path) ? path : '/lovelace', window.location.origin);
    window.location.assign(destination.origin === window.location.origin ? destination.href : '/lovelace');
  }

  async save() {
    if (this.saving || !this.dirty || this.problems()) return;
    this.saving = true;
    this.error = '';
    this.render();
    try {
      const result = await this._hass.callWS({type:'sonnenstrom/settings/save', original:this.original, options:this.cleaned()});
      this.reset(result.options);
      this.notice = this.t.saved;
    } catch (error) {
      this.error = error.message || this.t.failed;
    } finally {
      this.saving = false;
      this.render();
    }
  }

  render() {
    if (!this._hass?.user?.is_admin) return;
    const root = this.shadowRoot;
    root.innerHTML = `<style>${STYLE}</style><main></main>`;
    this.badges.clear();
    const main = root.querySelector('main');
    this.button(main, `← ${this.t.dashboard}`, () => this.navigateBack(), {disabled: this.saving});
    this.el('h1', 'Sonnenstrom', main);
    if (this.error) this.el('p', this.error, main).setAttribute('role', 'alert');
    if (!this.draft) {
      if (this.loading) this.el('p', this.t.loading, main);
      else this.button(main, this.t.retry, () => this.load());
      return;
    }
    const content = this.el('div', undefined, main);
    content.inert = Boolean(this.saving);
    this.modeSection(content);
    this.gridSection(content);
    this.vartaSection(content);
    this.devicesSection(content);
    this.pvSection(content);
    this.nightSection(content);
    this.fixedSection(content);
    const footer = this.el('footer', undefined, main);
    this.el('span', '', footer, 'hint');
    this.button(footer, this.t.save, () => this.save(), {className:'primary'});
    this.updateFooter();
    this.updateStatus();
    this.updateLive();
  }
}

if (!customElements.get('sonnenstrom-settings')) customElements.define('sonnenstrom-settings', SonnenstromSettings);
