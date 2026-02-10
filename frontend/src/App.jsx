import { useState, useEffect, useRef } from 'react';
import { clsx } from 'clsx';
import { Play, Activity, Terminal, CheckCircle, BarChart3, Settings } from 'lucide-react';
import { GlassCard } from './components/GlassCard';
import { motion, AnimatePresence } from 'framer-motion';

const API_Base = "http://127.0.0.1:8000";

function App() {
    const [activeTab, setActiveTab] = useState('monitor');
    const [config, setConfig] = useState({ models: [], tasks: [], evaluators: [] });
    const [selectedModel, setSelectedModel] = useState('');
    const [selectedTask, setSelectedTask] = useState('');
    const [isRunning, setIsRunning] = useState(false);
    const [logs, setLogs] = useState([]);
    const [progress, setProgress] = useState(0);
    const logsEndRef = useRef(null);

    useEffect(() => {
        // Fetch initial config
        fetch(`${API_Base}/api/config`)
            .then(res => res.json())
            .then(data => {
                setConfig(data);
                if (data.models.length > 0) setSelectedModel(data.models[0]);
                if (data.tasks.length > 0) setSelectedTask(data.tasks[0]);
            })
            .catch(err => console.error("Failed to fetch config:", err));
    }, []);

    const startRun = async () => {
        setIsRunning(true);
        setLogs([]);
        setProgress(0);
        setActiveTab('monitor');

        try {
            await fetch(`${API_Base}/api/run`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    model_name: selectedModel,
                    task_name: selectedTask,
                    evaluator_names: config.evaluators
                })
            });

            // Connect WebSocket
            const ws = new WebSocket(`ws://127.0.0.1:8000/ws/logs`);
            ws.onmessage = (event) => {
                const msg = event.data;
                setLogs(prev => [...prev, msg]);

                // Parse progress from log string (hacky MVP)
                if (msg.includes("Progress:")) {
                    const match = msg.match(/Progress: (\d+)%/);
                    if (match) setProgress(parseInt(match[1]));
                }

                if (msg.includes("completed successfully")) {
                    setIsRunning(false);
                    ws.close();
                    setProgress(100);
                }
            };

        } catch (err) {
            console.error("Run failed:", err);
            setIsRunning(false);
        }
    };

    useEffect(() => {
        logsEndRef.current?.scrollIntoView({ behavior: "smooth" });
    }, [logs]);

    return (
        <div className="min-h-screen p-8 text-slate-200 selection:bg-purple-500/30">
            <header className="mb-12 flex items-center justify-between">
                <div className="flex items-center gap-4">
                    <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-gradient-to-br from-purple-500 to-blue-600 shadow-lg shadow-purple-500/20">
                        <Activity className="text-white" />
                    </div>
                    <div>
                        <h1 className="text-3xl font-bold tracking-tight text-white">EvalX</h1>
                        <p className="text-slate-400">Production AI Evaluation Framework</p>
                    </div>
                </div>
                <div className="flex gap-4">
                    <button className="rounded-full bg-white/5 px-4 py-2 text-sm font-medium backdrop-blur-md transition hover:bg-white/10">Documentation</button>
                    <button className="rounded-full bg-purple-500 px-4 py-2 text-sm font-medium text-white shadow-lg shadow-purple-500/20 transition hover:bg-purple-400">GitHub</button>
                </div>
            </header>

            <main className="grid grid-cols-1 gap-8 lg:grid-cols-3">
                {/* Config Panel */}
                <div className="lg:col-span-1">
                    <GlassCard className="h-full">
                        <div className="mb-6 flex items-center gap-3 border-b border-white/10 pb-4">
                            <Settings className="text-purple-400" />
                            <h2 className="text-xl font-semibold text-white">Configuration</h2>
                        </div>

                        <div className="space-y-6">
                            <div>
                                <label className="mb-2 block text-sm font-medium text-slate-400">Model</label>
                                <select
                                    value={selectedModel}
                                    onChange={(e) => setSelectedModel(e.target.value)}
                                    className="w-full rounded-lg border border-white/10 bg-black/20 p-3 text-white backdrop-blur focus:border-purple-500 focus:outline-none"
                                >
                                    {config.models.map(m => <option key={m} value={m}>{m}</option>)}
                                </select>
                            </div>

                            <div>
                                <label className="mb-2 block text-sm font-medium text-slate-400">Task</label>
                                <select
                                    value={selectedTask}
                                    onChange={(e) => setSelectedTask(e.target.value)}
                                    className="w-full rounded-lg border border-white/10 bg-black/20 p-3 text-white backdrop-blur focus:border-purple-500 focus:outline-none"
                                >
                                    {config.tasks.map(t => <option key={t} value={t}>{t}</option>)}
                                </select>
                            </div>

                            <div>
                                <label className="mb-2 block text-sm font-medium text-slate-400">Evaluators</label>
                                <div className="flex flex-wrap gap-2">
                                    {config.evaluators.map(ev => (
                                        <span key={ev} className="rounded-full border border-purple-500/30 bg-purple-500/10 px-3 py-1 text-xs text-purple-300">
                                            {ev}
                                        </span>
                                    ))}
                                </div>
                            </div>

                            <button
                                onClick={startRun}
                                disabled={isRunning}
                                className="group mt-8 flex w-full items-center justify-center gap-2 rounded-lg bg-gradient-to-r from-blue-600 to-purple-600 p-4 font-bold text-white shadow-lg shadow-purple-900/20 transition hover:scale-[1.02] hover:shadow-purple-900/40 disabled:opacity-50"
                            >
                                {isRunning ? (
                                    <>
                                        <div className="h-4 w-4 animate-spin rounded-full border-2 border-white/30 border-t-white" />
                                        Running...
                                    </>
                                ) : (
                                    <>
                                        <Play className="h-5 w-5 fill-current" />
                                        Start Evaluation
                                    </>
                                )}
                            </button>
                        </div>
                    </GlassCard>
                </div>

                {/* Visualization Panel */}
                <div className="lg:col-span-2">
                    <div className="mb-6 flex gap-4">
                        <button
                            onClick={() => setActiveTab('monitor')}
                            className={clsx(
                                "flex items-center gap-2 rounded-lg px-4 py-2 text-sm font-medium transition",
                                activeTab === 'monitor' ? "bg-white/10 text-white" : "text-slate-400 hover:text-white"
                            )}
                        >
                            <Terminal className="h-4 w-4" /> Live Monitor
                        </button>
                        <button
                            onClick={() => setActiveTab('results')}
                            className={clsx(
                                "flex items-center gap-2 rounded-lg px-4 py-2 text-sm font-medium transition",
                                activeTab === 'results' ? "bg-white/10 text-white" : "text-slate-400 hover:text-white"
                            )}
                        >
                            <BarChart3 className="h-4 w-4" /> Results
                        </button>
                    </div>

                    <AnimatePresence mode="wait">
                        {activeTab === 'monitor' && (
                            <motion.div
                                key="monitor"
                                initial={{ opacity: 0, y: 10 }}
                                animate={{ opacity: 1, y: 0 }}
                                exit={{ opacity: 0, y: -10 }}
                            >
                                <GlassCard className="min-h-[500px]">
                                    <div className="mb-4 flex items-center justify-between">
                                        <h3 className="font-semibold text-white">Live Logs</h3>
                                        <div className="rounded-full bg-black/40 px-3 py-1 text-xs text-slate-400">
                                            {logs.length} lines
                                        </div>
                                    </div>

                                    {/* Progress Bar */}
                                    <div className="mb-6 h-2 w-full overflow-hidden rounded-full bg-black/40">
                                        <motion.div
                                            className="h-full bg-gradient-to-r from-blue-500 to-purple-500"
                                            initial={{ width: 0 }}
                                            animate={{ width: `${progress}%` }}
                                            transition={{ type: "spring", stiffness: 50 }}
                                        />
                                    </div>

                                    <div className="h-[400px] overflow-y-auto rounded-lg bg-black/60 p-4 font-mono text-sm text-slate-300 shadow-inner">
                                        {logs.length === 0 ? (
                                            <div className="flex h-full items-center justify-center text-slate-600">
                                                Ready to start...
                                            </div>
                                        ) : (
                                            logs.map((log, i) => (
                                                <div key={i} className="mb-1 border-l-2 border-transparent hover:border-purple-500/50 hover:bg-white/5 pl-2">
                                                    <span className="mr-2 text-green-500">➜</span>
                                                    {log}
                                                </div>
                                            ))
                                        )}
                                        <div ref={logsEndRef} />
                                    </div>
                                </GlassCard>
                            </motion.div>
                        )}

                        {activeTab === 'results' && (
                            <motion.div
                                key="results"
                                initial={{ opacity: 0, y: 10 }}
                                animate={{ opacity: 1, y: 0 }}
                                exit={{ opacity: 0, y: -10 }}
                            >
                                <GlassCard className="min-h-[500px] flex items-center justify-center">
                                    <div className="text-center">
                                        <CheckCircle className="mx-auto mb-4 h-16 w-16 text-green-500" />
                                        <h3 className="text-2xl font-bold text-white">Run Completed</h3>
                                        <p className="text-slate-400">View detailed report in <code className="rounded bg-white/10 px-1">output/</code> directory.</p>

                                        <div className="mt-8 grid grid-cols-3 gap-4 text-left">
                                            <div className="rounded-lg bg-white/5 p-4">
                                                <div className="text-xs text-slate-400 shadow-black">Accuracy</div>
                                                <div className="text-2xl font-bold text-blue-400">85%</div>
                                            </div>
                                            <div className="rounded-lg bg-white/5 p-4">
                                                <div className="text-xs text-slate-400">Latency</div>
                                                <div className="text-2xl font-bold text-purple-400">120ms</div>
                                            </div>
                                            <div className="rounded-lg bg-white/5 p-4">
                                                <div className="text-xs text-slate-400">Robustness</div>
                                                <div className="text-2xl font-bold text-green-400">0.92</div>
                                            </div>
                                        </div>
                                    </div>
                                </GlassCard>
                            </motion.div>
                        )}
                    </AnimatePresence>
                </div>
            </main>
        </div>
    );
}

export default App;
