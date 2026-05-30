import { useEffect, useMemo, useState } from 'react';
import { api } from './api/client.js';

const pages = [
  ['dashboard', 'Dashboard'],
  ['vehicles', 'Vehicle Setup'],
  ['worlds', 'World Setup'],
  ['gcs', 'GCS Connection'],
  ['herelink', 'Herelink'],
  ['missions', 'Mission Control'],
  ['scenarios', 'Scenario Training'],
  ['logs', 'Logs'],
  ['reports', 'Reports'],
  ['settings', 'Settings'],
];

const frameOptions = ['quad', 'hexa', 'octa', 'y6'];
const missionOptions = [
  'missions/square_mission.waypoints',
  'missions/survey_grid.waypoints',
  'missions/rtl_test.waypoints',
  'missions/landing_accuracy.waypoints',
];

const fallbackVehicles = [
  { id: 'custom_quad', name: 'Custom Quad', frame: 'gazebo-custom_quad', status: 'draft' },
  { id: 'gazebo_iris', name: 'Gazebo Iris', frame: 'gazebo-iris', status: 'upstream-test' },
];

const fallbackWorlds = [
  { id: 'training_field', name: 'Training Field' },
  { id: 'runway_test', name: 'Runway Test' },
  { id: 'obstacle_course', name: 'Obstacle Course' },
  { id: 'urban_survey_area', name: 'Urban Survey Area' },
  { id: 'gps_challenge_area', name: 'GPS Challenge Area' },
];

function classNames(...items) {
  return items.filter(Boolean).join(' ');
}

function Panel({ title, children, action }) {
  return (
    <section className="rounded-md border border-slate-700/80 bg-slate-900/70 p-5 shadow-xl shadow-black/20">
      <div className="flex flex-col gap-3 border-b border-slate-800 pb-4 sm:flex-row sm:items-center sm:justify-between">
        <h2 className="text-lg font-semibold text-slate-100">{title}</h2>
        {action}
      </div>
      <div className="mt-5">{children}</div>
    </section>
  );
}

function StatusCard({ label, value, tone = 'neutral' }) {
  const toneClass = {
    neutral: 'border-slate-700 bg-slate-900',
    good: 'border-emerald-500/40 bg-emerald-950/40',
    warn: 'border-amber-500/40 bg-amber-950/40',
    active: 'border-cyan-500/40 bg-cyan-950/40',
  }[tone];

  return (
    <div className={classNames('rounded-md border p-4', toneClass)}>
      <div className="text-xs font-semibold uppercase tracking-wide text-slate-400">{label}</div>
      <div className="mt-2 min-h-8 text-xl font-semibold text-slate-100">{value}</div>
    </div>
  );
}

function Field({ label, children, help }) {
  return (
    <label className="block">
      <span className="text-sm font-semibold text-slate-200">{label}</span>
      <div className="mt-2">{children}</div>
      {help ? <p className="mt-2 text-sm leading-5 text-slate-400">{help}</p> : null}
    </label>
  );
}

function Input(props) {
  return (
    <input
      {...props}
      className="h-11 w-full rounded-md border border-slate-700 bg-slate-950 px-3 text-sm text-slate-100 outline-none focus:border-cyan-400 focus:ring-2 focus:ring-cyan-500/20"
    />
  );
}

function Select(props) {
  return (
    <select
      {...props}
      className="h-11 w-full rounded-md border border-slate-700 bg-slate-950 px-3 text-sm text-slate-100 outline-none focus:border-cyan-400 focus:ring-2 focus:ring-cyan-500/20"
    />
  );
}

function Button({ tone = 'primary', className = '', ...props }) {
  const toneClass = {
    primary: 'bg-cyan-500 text-slate-950 hover:bg-cyan-400',
    danger: 'bg-rose-500 text-white hover:bg-rose-400',
    secondary: 'border border-slate-700 bg-slate-900 text-slate-100 hover:bg-slate-800',
    success: 'bg-emerald-500 text-slate-950 hover:bg-emerald-400',
  }[tone];

  return (
    <button
      {...props}
      className={classNames(
        'h-11 rounded-md px-4 text-sm font-semibold transition disabled:cursor-not-allowed disabled:opacity-50',
        toneClass,
        className,
      )}
    />
  );
}

function Notice({ message, tone = 'info' }) {
  if (!message) return null;
  const toneClass = tone === 'error' ? 'border-rose-500/40 bg-rose-950/40 text-rose-100' : 'border-cyan-500/40 bg-cyan-950/40 text-cyan-100';
  return <div className={classNames('rounded-md border px-4 py-3 text-sm', toneClass)}>{message}</div>;
}

function DashboardPage({ state, actions }) {
  return (
    <div className="grid gap-5">
      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        <StatusCard label="SITL Status" value={state.simulator.running ? 'Running' : 'Stopped'} tone={state.simulator.running ? 'active' : 'neutral'} />
        <StatusCard label="Gazebo Status" value={state.simulator.running && !state.noGazebo ? 'Launched' : 'Not running'} tone={state.simulator.running && !state.noGazebo ? 'active' : 'neutral'} />
        <StatusCard label="QGroundControl" value={state.qgc.status} tone={state.qgc.status === 'Target configured' ? 'good' : 'neutral'} />
        <StatusCard label="Herelink" value={state.herelink.status} tone={state.herelink.status === 'Target configured' ? 'good' : 'neutral'} />
      </div>

      <Panel title="Current Setup">
        <div className="grid gap-4 md:grid-cols-3">
          <StatusCard label="Selected Vehicle" value={state.selectedVehicle} tone="active" />
          <StatusCard label="Selected World" value={state.selectedWorld} tone="active" />
          <StatusCard label="Selected Scenario" value={state.selectedScenario || 'None selected'} tone="active" />
        </div>
        <div className="mt-5 flex flex-col gap-3 sm:flex-row">
          <Button onClick={actions.startSimulator}>Start Simulator</Button>
          <Button tone="danger" onClick={actions.stopSimulator}>Stop Simulator</Button>
        </div>
      </Panel>
    </div>
  );
}

function VehicleSetupPage({ vehicles, selectedVehicle, setSelectedVehicle, frame, setFrame }) {
  return (
    <Panel title="Vehicle Setup">
      <div className="grid gap-5 md:grid-cols-2">
        <Field label="Vehicle">
          <Select value={selectedVehicle} onChange={(event) => setSelectedVehicle(event.target.value)}>
            {vehicles.map((vehicle) => <option key={vehicle.id} value={vehicle.id}>{vehicle.name || vehicle.id}</option>)}
          </Select>
        </Field>
        <Field label="Multicopter Frame" help="Frame selectors are prepared for SITL frame launchers; Gazebo JSON currently maps through selected vehicle.">
          <Select value={frame} onChange={(event) => setFrame(event.target.value)}>
            {frameOptions.map((option) => <option key={option} value={option}>{option}</option>)}
          </Select>
        </Field>
      </div>
      <div className="mt-5 grid gap-3 md:grid-cols-2">
        {vehicles.map((vehicle) => (
          <div key={vehicle.id} className="rounded-md border border-slate-800 bg-slate-950 p-4">
            <div className="font-semibold text-slate-100">{vehicle.name || vehicle.id}</div>
            <div className="mt-2 text-sm text-slate-400">Frame: {vehicle.frame || 'not set'}</div>
            <div className="text-sm text-slate-400">Status: {vehicle.status || 'available'}</div>
          </div>
        ))}
      </div>
    </Panel>
  );
}

function WorldSetupPage({ worlds, selectedWorld, setSelectedWorld }) {
  return (
    <Panel title="World Setup">
      <Field label="World">
        <Select value={selectedWorld} onChange={(event) => setSelectedWorld(event.target.value)}>
          {worlds.map((world) => <option key={world.id} value={world.id}>{world.name || world.id}</option>)}
        </Select>
      </Field>
      <div className="mt-5 grid gap-3 md:grid-cols-2">
        {worlds.map((world) => (
          <div key={world.id} className="rounded-md border border-slate-800 bg-slate-950 p-4">
            <div className="font-semibold text-slate-100">{world.name || world.id}</div>
            <div className="mt-2 text-sm leading-5 text-slate-400">{world.description || world.path || 'Gazebo training world'}</div>
          </div>
        ))}
      </div>
    </Panel>
  );
}

function GCSConnectionPage({ qgc, setQgc, connect }) {
  return (
    <Panel title="QGroundControl Connection">
      <div className="grid gap-5 md:grid-cols-2">
        <Field label="QGC IP"><Input value={qgc.ip} onChange={(event) => setQgc({ ...qgc, ip: event.target.value })} /></Field>
        <Field label="QGC UDP Port"><Input type="number" value={qgc.port} onChange={(event) => setQgc({ ...qgc, port: Number(event.target.value) })} /></Field>
      </div>
      <div className="mt-5"><Button onClick={connect}>Connect</Button></div>
    </Panel>
  );
}

function HerelinkConnectionPage({ herelink, setHerelink, connect }) {
  return (
    <Panel title="Herelink Connection">
      <div className="grid gap-5 md:grid-cols-2">
        <Field label="Herelink IP" help="Enter the actual Herelink IP from the same Wi-Fi subnet before configuring the target.">
          <Input value={herelink.ip} placeholder="Example: 192.168.0.10" onChange={(event) => setHerelink({ ...herelink, ip: event.target.value })} />
        </Field>
        <Field label="Herelink UDP Port"><Input type="number" value={herelink.port} onChange={(event) => setHerelink({ ...herelink, port: Number(event.target.value) })} /></Field>
      </div>
      <div className="mt-5"><Button onClick={connect}>Connect</Button></div>
      <div className="mt-6 rounded-md border border-slate-800 bg-slate-950 p-4 text-sm leading-6 text-slate-300">
        <div className="font-semibold text-slate-100">Setup instructions</div>
        <p className="mt-2">Connect the PC and Herelink to the same Wi-Fi, find the Herelink IP, configure it here, open QGC/Solex on Herelink, then confirm heartbeat.</p>
      </div>
    </Panel>
  );
}

function MissionControlPage({ mission, setMission, uploadMission }) {
  return (
    <Panel title="Mission Control">
      <div className="grid gap-5 md:grid-cols-2">
        <Field label="Mission">
          <Select value={mission} onChange={(event) => setMission(event.target.value)}>
            {missionOptions.map((option) => <option key={option} value={option}>{option.replace('missions/', '')}</option>)}
          </Select>
        </Field>
      </div>
      <div className="mt-5 flex flex-wrap gap-3">
        <Button onClick={uploadMission}>Upload Mission</Button>
        <Button tone="success" onClick={() => alert('Start mission is handled through QGC/MAVProxy AUTO mode or upload with arm-and-start. Placeholder control only.')}>Start Mission</Button>
        <Button tone="secondary" onClick={() => alert('RTL command endpoint is not implemented yet. Use QGC or MAVProxy for now.')}>RTL</Button>
        <Button tone="secondary" onClick={() => alert('Land command endpoint is not implemented yet. Use QGC or MAVProxy for now.')}>Land</Button>
        <Button tone="secondary" disabled>Pause/Resume Placeholder</Button>
      </div>
      <p className="mt-4 text-sm text-slate-400">No fake telemetry is shown here. Mission progress should be monitored in QGroundControl or SITL logs until telemetry streaming is implemented.</p>
    </Panel>
  );
}

function ScenarioTrainingPage({ scenarios, selectedScenario, setSelectedScenario, applyScenario }) {
  const scenario = scenarios.find((item) => item.id === selectedScenario);
  return (
    <Panel title="Scenario Training">
      <Field label="Scenario">
        <Select value={selectedScenario} onChange={(event) => setSelectedScenario(event.target.value)}>
          {scenarios.map((item) => <option key={item.id} value={item.id}>{item.title || item.name || item.id}</option>)}
        </Select>
      </Field>
      <div className="mt-5 flex gap-3">
        <Button onClick={applyScenario}>Apply Scenario</Button>
        <Button tone="secondary" onClick={() => alert('Use reset steps shown in the scenario definition. Automated reset endpoint is not implemented yet.')}>Reset Scenario</Button>
      </div>
      {scenario ? (
        <div className="mt-6 grid gap-4 lg:grid-cols-2">
          <ScenarioBlock title="Instructor Notes" items={scenario.instructor_notes} />
          <ScenarioBlock title="Expected Trainee Action" items={scenario.expected_trainee_action} />
          <ScenarioBlock title="Pass Criteria" items={scenario.pass_fail_criteria?.pass} />
          <ScenarioBlock title="Fail Criteria" items={scenario.pass_fail_criteria?.fail} />
        </div>
      ) : null}
    </Panel>
  );
}

function ScenarioBlock({ title, items = [] }) {
  return (
    <div className="rounded-md border border-slate-800 bg-slate-950 p-4">
      <div className="font-semibold text-slate-100">{title}</div>
      <ul className="mt-3 space-y-2 text-sm text-slate-400">
        {items.map((item) => <li key={item}>{item}</li>)}
      </ul>
    </div>
  );
}

function LogsPage({ sessions, refreshLogs, generateReport, showLogPath }) {
  return (
    <Panel title="Logs" action={<Button tone="secondary" onClick={refreshLogs}>Refresh</Button>}>
      <div className="grid gap-3">
        {sessions.length === 0 ? <p className="text-sm text-slate-400">No log sessions found.</p> : null}
        {sessions.map((session) => (
          <div key={session.path} className="rounded-md border border-slate-800 bg-slate-950 p-4">
            <div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
              <div>
                <div className="font-semibold text-slate-100">{session.id}</div>
                <div className="mt-1 text-sm text-slate-500">{session.path}</div>
              </div>
              <div className="flex flex-wrap gap-2">
                <Button tone="secondary" onClick={() => showLogPath(session.path)}>Open Logs</Button>
                <Button tone="secondary" onClick={() => generateReport(session.id)}>Generate Report</Button>
              </div>
            </div>
            <div className="mt-3 grid gap-2 text-sm text-slate-400">
              {session.files?.map((file) => <div key={file.path}>{file.name} · {file.size_bytes} bytes</div>)}
            </div>
          </div>
        ))}
      </div>
    </Panel>
  );
}

function ReportsPage({ report, sessions, refreshReportSessions, generateReport }) {
  const [selectedSession, setSelectedSession] = useState('');

  return (
    <Panel title="Reports">
      <div className="grid gap-4 md:grid-cols-[1fr_auto_auto]">
        <Field label="Session">
          <Select value={selectedSession} onChange={(event) => setSelectedSession(event.target.value)}>
            <option value="">Select a session</option>
            {sessions.map((session) => <option key={session.session_id} value={session.session_id}>{session.session_id}</option>)}
          </Select>
        </Field>
        <div className="flex items-end">
          <Button tone="secondary" onClick={refreshReportSessions}>Refresh Sessions</Button>
        </div>
        <div className="flex items-end">
          <Button disabled={!selectedSession} onClick={() => generateReport(selectedSession)}>Generate Draft Report</Button>
        </div>
      </div>
      {report ? (
        <pre className="mt-5 overflow-auto rounded-md border border-slate-800 bg-slate-950 p-4 text-sm text-slate-300">{JSON.stringify(report, null, 2)}</pre>
      ) : (
        <p className="mt-4 text-sm text-slate-400">Reports are generated as Markdown files and the API returns the generated report path. Automated scoring is not implemented yet.</p>
      )}
    </Panel>
  );
}

function SettingsPage({ noGazebo, setNoGazebo, noMap, setNoMap }) {
  return (
    <Panel title="Settings">
      <div className="grid gap-4">
        <label className="flex items-center gap-3 text-sm text-slate-200"><input type="checkbox" checked={noGazebo} onChange={(event) => setNoGazebo(event.target.checked)} /> Start without Gazebo</label>
        <label className="flex items-center gap-3 text-sm text-slate-200"><input type="checkbox" checked={noMap} onChange={(event) => setNoMap(event.target.checked)} /> Start without SITL map</label>
        <p className="text-sm text-slate-400">API base URL: {import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'}</p>
      </div>
    </Panel>
  );
}

function App() {
  const [page, setPage] = useState('dashboard');
  const [vehicles, setVehicles] = useState(fallbackVehicles);
  const [worlds, setWorlds] = useState(fallbackWorlds);
  const [scenarios, setScenarios] = useState([]);
  const [selectedVehicle, setSelectedVehicle] = useState('custom_quad');
  const [selectedWorld, setSelectedWorld] = useState('training_field');
  const [selectedScenario, setSelectedScenario] = useState('');
  const [frame, setFrame] = useState('quad');
  const [mission, setMission] = useState(missionOptions[0]);
  const [qgc, setQgc] = useState({ ip: '127.0.0.1', port: 14550, status: 'Not configured' });
  const [herelink, setHerelink] = useState({ ip: '', port: 14550, status: 'Not configured' });
  const [simulator, setSimulator] = useState({ running: false });
  const [sessions, setSessions] = useState([]);
  const [reportSessions, setReportSessions] = useState([]);
  const [report, setReport] = useState(null);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const [noGazebo, setNoGazebo] = useState(false);
  const [noMap, setNoMap] = useState(false);

  useEffect(() => {
    loadInitialData();
  }, []);

  async function runAction(action) {
    setError('');
    setMessage('');
    try {
      return await action();
    } catch (actionError) {
      setError(actionError.message);
      return null;
    }
  }

  function validateEndpoint(label, target) {
    if (!target.ip.trim()) {
      throw new Error(`${label} IP is required before configuring a MAVLink output.`);
    }
    if (!Number.isInteger(target.port) || target.port < 1 || target.port > 65535) {
      throw new Error(`${label} UDP port must be between 1 and 65535.`);
    }
  }

  async function loadInitialData() {
    await runAction(async () => {
      const [health, vehicleData, worldData, scenarioData] = await Promise.all([
        api.health(),
        api.vehicles(),
        api.worlds(),
        api.scenarios(),
      ]);
      setVehicles(vehicleData.length ? vehicleData : fallbackVehicles);
      setWorlds(worldData.length ? worldData : fallbackWorlds);
      setScenarios(scenarioData);
      setSelectedScenario(scenarioData[0]?.id || '');
      setSimulator(health.simulator || { running: false });
      setMessage('Backend online');
    });
    await refreshReportSessions();
  }

  async function startSimulator() {
    const result = await runAction(() => api.startSimulator({
      vehicle: selectedVehicle,
      world: selectedWorld,
      qgc_ip: qgc.status === 'Target configured' ? qgc.ip : null,
      qgc_port: qgc.port,
      herelink_ip: herelink.status === 'Target configured' ? herelink.ip : null,
      herelink_port: herelink.port,
      no_gazebo: noGazebo,
      no_map: noMap,
    }));
    if (result) {
      setSimulator({ running: true, ...result });
      setMessage(`Simulator started. Session: ${result.session_dir}`);
    }
  }

  async function stopSimulator() {
    const result = await runAction(() => api.stopSimulator());
    if (result) {
      setSimulator({ running: false });
      setMessage(result.message || 'Simulator stop requested');
    }
  }

  async function connectQgc() {
    const result = await runAction(() => {
      validateEndpoint('QGC', qgc);
      return api.connectQgc({ ip: qgc.ip, port: qgc.port });
    });
    if (result) {
      setQgc((current) => ({ ...current, status: 'Target configured' }));
      setMessage(`QGC MAVLink output target configured at ${result.ip}:${result.port}. Confirm heartbeat in QGroundControl after simulator launch.`);
    }
  }

  async function connectHerelink() {
    const result = await runAction(() => {
      validateEndpoint('Herelink', herelink);
      return api.connectHerelink({ ip: herelink.ip, port: herelink.port });
    });
    if (result) {
      setHerelink((current) => ({ ...current, status: 'Target configured' }));
      setMessage(`Herelink MAVLink output target configured at ${result.ip}:${result.port}. Confirm heartbeat in Herelink QGC/Solex after simulator launch.`);
    }
  }

  async function uploadMission() {
    const result = await runAction(() => api.uploadMission({ mission, connect: `udp:${qgc.ip}:${qgc.port}` }));
    if (result) setMessage('Mission upload command completed');
  }

  async function applyScenario() {
    const result = await runAction(() => api.applyScenario({ scenario_id: selectedScenario, connect: `udp:${qgc.ip}:${qgc.port}` }));
    if (result) setMessage('Scenario apply command completed');
  }

  async function refreshLogs() {
    const result = await runAction(() => api.listLogSessions());
    if (result) setSessions(result);
  }

  async function refreshReportSessions() {
    const result = await runAction(() => api.listReportSessions());
    if (result) setReportSessions(result);
  }

  async function generateReport(sessionId) {
    const result = await runAction(() => api.generateReport({ session_id: sessionId, notes: 'Generated from frontend console' }));
    if (result) {
      setReport(result);
      setMessage(`Report generated: ${result.path}`);
    }
  }

  function showLogPath(path) {
    setError('');
    setMessage(`Log session path: ${path}`);
  }

  const content = useMemo(() => {
    const shared = { vehicles, worlds, scenarios, selectedVehicle, setSelectedVehicle, selectedWorld, setSelectedWorld, selectedScenario, setSelectedScenario };
    if (page === 'dashboard') return <DashboardPage state={{ selectedVehicle, selectedWorld, selectedScenario, simulator, qgc, herelink, noGazebo }} actions={{ startSimulator, stopSimulator }} />;
    if (page === 'vehicles') return <VehicleSetupPage {...shared} frame={frame} setFrame={setFrame} />;
    if (page === 'worlds') return <WorldSetupPage {...shared} />;
    if (page === 'gcs') return <GCSConnectionPage qgc={qgc} setQgc={setQgc} connect={connectQgc} />;
    if (page === 'herelink') return <HerelinkConnectionPage herelink={herelink} setHerelink={setHerelink} connect={connectHerelink} />;
    if (page === 'missions') return <MissionControlPage mission={mission} setMission={setMission} uploadMission={uploadMission} />;
    if (page === 'scenarios') return <ScenarioTrainingPage {...shared} applyScenario={applyScenario} />;
    if (page === 'logs') return <LogsPage sessions={sessions} refreshLogs={refreshLogs} generateReport={generateReport} showLogPath={showLogPath} />;
    if (page === 'reports') return <ReportsPage report={report} sessions={reportSessions} refreshReportSessions={refreshReportSessions} generateReport={generateReport} />;
    return <SettingsPage noGazebo={noGazebo} setNoGazebo={setNoGazebo} noMap={noMap} setNoMap={setNoMap} />;
  }, [page, vehicles, worlds, scenarios, selectedVehicle, selectedWorld, selectedScenario, simulator, qgc, herelink, frame, mission, sessions, reportSessions, report, noGazebo, noMap]);

  return (
    <main className="min-h-screen text-slate-100">
      <div className="grid min-h-screen lg:grid-cols-[260px_1fr]">
        <aside className="border-b border-slate-800 bg-slate-950/95 p-4 lg:border-b-0 lg:border-r">
          <div className="mb-6">
            <div className="text-xs font-semibold uppercase tracking-[0.2em] text-cyan-400">UAV Simulator</div>
            <div className="mt-2 text-xl font-semibold">Mission Console</div>
          </div>
          <nav className="grid gap-1">
            {pages.map(([id, label]) => (
              <button
                key={id}
                className={classNames('h-10 rounded-md px-3 text-left text-sm transition', page === id ? 'bg-cyan-500 text-slate-950' : 'text-slate-300 hover:bg-slate-900')}
                onClick={() => setPage(id)}
              >
                {label}
              </button>
            ))}
          </nav>
        </aside>
        <section className="p-4 md:p-6 xl:p-8">
          <header className="mb-6 flex flex-col gap-3 border-b border-slate-800 pb-5 md:flex-row md:items-end md:justify-between">
            <div>
              <div className="text-sm font-semibold uppercase tracking-wide text-cyan-400">ArduPilot SITL · Gazebo Harmonic</div>
              <h1 className="mt-1 text-3xl font-semibold">{pages.find(([id]) => id === page)?.[1]}</h1>
            </div>
            <div className="text-sm text-slate-400">No live telemetry is displayed until backend telemetry streaming is implemented.</div>
          </header>
          <div className="mb-5 grid gap-3">
            <Notice message={message} />
            <Notice message={error} tone="error" />
          </div>
          {content}
        </section>
      </div>
    </main>
  );
}

export default App;
