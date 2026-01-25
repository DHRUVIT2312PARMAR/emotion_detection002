"use client";

import { useEffect, useState, useRef } from "react";
import { API_BASE_URL } from "../lib/config";
import {
    Activity,
    Users,
    Smile,
    Camera,
    Globe,
    RefreshCw,
    AlertCircle,
    Play,
    Pause,
    Power
} from "lucide-react";

// Types
interface EmotionStats {
    [key: string]: number;
}

interface SystemStatus {
    camera: string;
    ai_model: string;
    backend: string;
}

interface BackendData {
    is_running: boolean;
    camera_url: string;
    emotion: string;
    age: string;
    gender: string;
    visitors: number;
    message: string;
    heatmap: string;
    emotion_stats: EmotionStats;
    system_status: SystemStatus;
}

const EMOTION_THEME_MAP = {
    'Happy': 'happy',
    'Sad': 'sad',
    'Angry': 'angry',
    'Neutral': 'amber',
    'Surprise': 'pink',
    'Fear': 'purple',
    'Disgust': 'teal'
};

export default function DashboardContent() {
    const [mounted, setMounted] = useState(false);
    const [data, setData] = useState<BackendData | null>(null);
    const [cameraUrlInput, setCameraUrlInput] = useState("");
    const [error, setError] = useState<string | null>(null);
    const [loading, setLoading] = useState(true);
    const [isRunning, setIsRunning] = useState(false);
    const [isConnecting, setIsConnecting] = useState(false);
    const [streamKey, setStreamKey] = useState(0);

    useEffect(() => {
        setMounted(true);
    }, []);

    // Polling logic for status monitoring
    useEffect(() => {
        const fetchStatus = async () => {
            try {
                const res = await fetch(`${API_BASE_URL}/status`);
                if (!res.ok) throw new Error("Backend connection failed");
                const json = await res.json();

                setData(json);
                setIsRunning(json.is_running);

                // Set initial input from backend if it exists
                if (json.camera_url && !cameraUrlInput) {
                    setCameraUrlInput(json.camera_url);
                }

                setError(null);
            } catch (err) {
                setError("Waiting for Python AI Brain...");
            } finally {
                setLoading(false);
            }
        };

        fetchStatus();
        const interval = setInterval(fetchStatus, 500);
        return () => clearInterval(interval);
    }, [cameraUrlInput]);

    const handleConnectCamera = async () => {
        if (!cameraUrlInput.trim()) {
            setError("Please enter a valid Camera URL");
            return;
        }

        setIsConnecting(true);
        setError(null);

        try {
            const res = await fetch(`${API_BASE_URL}/set_camera_url`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ url: cameraUrlInput })
            });

            if (res.ok) {
                setStreamKey(Date.now());
            }

            if (!res.ok) {
                const errData = await res.json();
                throw new Error(errData.error || "Connection failed");
            }

            // Artificial delay to show connection state
            setTimeout(() => setIsConnecting(false), 1500);
        } catch (err: any) {
            setError(err.message);
            setIsConnecting(false);
        }
    };

    const toggleSystem = async (command: 'start' | 'stop') => {
        try {
            const res = await fetch(`${API_BASE_URL}/control`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ command })
            });
            if (res.ok) {
                setIsRunning(command === 'start');
                // Refresh the stream source
                setStreamKey(Date.now());
            }
        } catch (err) {
            console.error("Control failed:", err);
            setError("Control command failed");
        }
    };

    if (!mounted) return null;

    if (!data && loading) {
        return (
            <div className="flex items-center justify-center min-h-screen bg-background text-slate-200">
                <div className="flex flex-col items-center gap-4">
                    <RefreshCw className="w-12 h-12 text-blue-500 animate-spin" />
                    <p className="text-xl font-medium text-slate-400 uppercase tracking-widest text-center">
                        Initializing AI Environment...
                    </p>
                </div>
            </div>
        );
    }

    const currentEmotion = data?.emotion || "Neutral";
    const accentColor = `var(--${data?.heatmap || 'amber'})`;
    const isCameraConnected = data?.system_status.camera === "Connected";

    return (
        <main className="min-h-screen p-4 md:p-8 bg-grid relative flex flex-col gap-6 overflow-x-hidden" data-emotion={currentEmotion}>

            {/* Dynamic Border Glow */}
            <div
                className="fixed inset-0 pointer-events-none transition-all duration-1000 z-50"
                style={{
                    boxShadow: isRunning
                        ? `inset 0 0 120px color-mix(in srgb, ${accentColor} 30%, transparent)`
                        : 'inset 0 0 120px rgba(255, 0, 0, 0.1)',
                    border: isRunning
                        ? `6px solid color-mix(in srgb, ${accentColor} 50%, transparent)`
                        : '6px solid rgba(255, 0, 0, 0.2)'
                }}
            />

            {/* Header Section */}
            <header className="flex flex-col xl:flex-row justify-between items-stretch xl:items-center gap-6 glass p-6 rounded-2xl animate-glow relative z-10">
                <div className="flex items-center gap-4">
                    <div className="p-2 rounded-xl bg-opacity-20 transition-colors duration-1000" style={{ backgroundColor: accentColor }}>
                        <Activity className="w-7 h-7" style={{ color: accentColor }} />
                    </div>
                    <div>
                        <h1 className="text-3xl font-black bg-clip-text text-transparent bg-gradient-to-r from-white to-slate-500 leading-tight">
                            Exhibition AI Brain
                        </h1>
                        <p className="text-slate-400 uppercase text-[10px] tracking-[0.4em] font-bold">Wireless Core v5.1</p>
                    </div>
                </div>

                {/* Camera URL Setup Interface */}
                <div className="flex-grow max-w-2xl px-4">
                    <div className="flex flex-col md:flex-row gap-3 items-stretch">
                        <div className="relative flex-grow group">
                            <input
                                type="text"
                                value={cameraUrlInput}
                                onChange={(e) => setCameraUrlInput(e.target.value)}
                                disabled={isRunning}
                                placeholder="Example: http://192.168.1.10:8080/video"
                                className="w-full bg-black/40 border-2 border-white/10 rounded-xl px-5 py-3 text-sm font-medium text-white focus:outline-none focus:border-blue-500/50 transition-all disabled:opacity-50"
                            />
                            <div className="absolute right-4 top-1/2 -translate-y-1/2">
                                <span className={`px-2 py-1 rounded text-[8px] font-black uppercase ${isCameraConnected ? 'bg-green-500/20 text-green-400' : 'bg-red-500/20 text-red-400'}`}>
                                    {data?.system_status.camera || "Offline"}
                                </span>
                            </div>
                        </div>
                        <button
                            onClick={handleConnectCamera}
                            disabled={isRunning || isConnecting}
                            className={`flex items-center justify-center gap-2 px-6 py-3 rounded-xl font-black uppercase tracking-widest text-xs transition-colors duration-300 ${isCameraConnected ? 'bg-green-600/20 text-green-400 border border-green-500/30' : 'bg-blue-600 text-white hover:bg-blue-500'} disabled:opacity-50`}
                        >
                            {isConnecting ? <RefreshCw className="w-4 h-4 animate-spin" /> : <Camera className="w-4 h-4" />}
                            {isCameraConnected ? "Camera Ready" : "Connect Camera"}
                        </button>
                    </div>
                </div>

                <div className="flex items-center gap-4 self-end xl:self-auto">
                    {/* Master Control Toggle */}
                    {!isRunning ? (
                        <button
                            onClick={() => toggleSystem('start')}
                            disabled={!isCameraConnected}
                            className="flex items-center gap-3 bg-green-600 hover:bg-green-500 text-white px-8 py-3 rounded-xl font-black uppercase tracking-widest transition-all hover:scale-105 active:scale-95 shadow-[0_0_20px_rgba(34,197,94,0.4)] disabled:opacity-30 disabled:grayscale disabled:scale-100"
                        >
                            <Play className="w-5 h-5 fill-current" />
                            Start AI
                        </button>
                    ) : (
                        <button
                            onClick={() => toggleSystem('stop')}
                            className="flex items-center gap-3 bg-red-600 hover:bg-red-500 text-white px-8 py-3 rounded-xl font-black uppercase tracking-widest transition-all hover:scale-105 active:scale-95 shadow-[0_0_20px_rgba(239,68,68,0.4)]"
                        >
                            <Pause className="w-5 h-5 fill-current" />
                            Stop AI
                        </button>
                    )}
                </div>
            </header>

            {/* Main Grid Layout */}
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 flex-grow relative z-10">

                {/* Left Column: Input Source & Live Results */}
                <section className="col-span-1 lg:col-span-8 flex flex-col gap-6">
                    <div className="glass rounded-3xl overflow-hidden relative flex-grow min-h-[500px] border-2 transition-colors duration-1000" style={{ borderColor: `color-mix(in srgb, ${accentColor} 25%, transparent)` }}>

                        {/* Camera Preview */}
                        <div className="absolute inset-0 bg-slate-900 flex items-center justify-center">
                            {isCameraConnected ? (
                                <>
                                    {/* Main Processed AI Feed */}
                                    <img
                                        src={`${API_BASE_URL}/video_feed?sk=${streamKey}`}
                                        className="w-full h-full object-contain"
                                        alt="AI Processed Stream"
                                        key={streamKey}
                                    />

                                    <div className="absolute top-6 left-6 px-4 py-2 glass-accent rounded-xl flex items-center gap-3 border border-white/10">
                                        <div className={`w-2.5 h-2.5 rounded-full ${isRunning ? 'bg-red-500 animate-pulse shadow-[0_0_10px_rgba(239,68,68,0.8)]' : 'bg-green-500 shadow-[0_0_10px_rgba(34,197,94,0.4)]'}`} />
                                        <span className="text-xs font-black tracking-widest uppercase text-white">
                                            {isRunning ? 'Live AI Analysis' : 'Camera Preview (AI Stopped)'}
                                        </span>
                                    </div>
                                </>
                            ) : (
                                <div className="flex flex-col items-center gap-6 opacity-40">
                                    <Power className="w-20 h-20 text-slate-600" />
                                    <p className="font-black uppercase tracking-[0.5em] text-sm text-slate-500 text-center">
                                        Wireless Camera Standby<br />
                                        <span className="text-[10px] tracking-widest opacity-60">
                                            Enter Phone Camera URL to Begin
                                        </span>
                                    </p>
                                </div>
                            )}
                        </div>

                        {/* Floating Results HUD */}
                        {isRunning && (
                            <div className="absolute inset-x-8 bottom-8 flex flex-col md:flex-row justify-between items-end gap-6 pointer-events-none">
                                <div className="glass p-8 rounded-2xl flex flex-col gap-2 min-w-[340px] border-l-8 backdrop-blur-2xl shadow-2xl transition-all duration-1000" style={{ borderColor: accentColor }}>
                                    <span className="text-[10px] uppercase tracking-[0.3em] font-black text-slate-500">Active Subject</span>
                                    <span className="text-7xl font-black leading-none transition-all duration-1000" style={{ color: accentColor }}>
                                        {currentEmotion}
                                    </span>
                                    <div className="flex gap-6 mt-4 pt-4 border-t border-white/5">
                                        <div className="flex flex-col">
                                            <span className="text-slate-600 text-[9px] font-black uppercase">Age Group</span>
                                            <span className="font-bold text-lg">{data?.age}</span>
                                        </div>
                                        <div className="flex flex-col">
                                            <span className="text-slate-600 text-[9px] font-black uppercase">Bio Gender</span>
                                            <span className="font-bold text-lg">{data?.gender}</span>
                                        </div>
                                    </div>
                                </div>

                                <div className="glass p-6 rounded-2xl max-w-sm text-right backdrop-blur-2xl border border-white/10 shadow-2xl">
                                    <p className="text-xl italic font-semibold leading-relaxed text-slate-200">
                                        {data?.message}
                                    </p>
                                </div>
                            </div>
                        )}
                    </div>
                </section>

                {/* Right Column: Historical Stats */}
                <section className="col-span-1 lg:col-span-4 flex flex-col gap-6">

                    {/* Visitor Count Card */}
                    <div className="glass p-8 rounded-3xl flex items-center justify-between border-b-8 border-blue-600 relative overflow-hidden group shadow-2xl">
                        <div className="absolute top-0 right-0 w-32 h-32 bg-blue-500/10 rounded-full -mr-16 -mt-16 blur-3xl text-blue-500" />
                        <div className="relative">
                            <p className="text-slate-500 text-[10px] font-black uppercase tracking-[0.3em]">Total Visitors Observed</p>
                            <h3 className="text-6xl font-black mt-2 tabular-nums transition-all">{data?.visitors}</h3>
                        </div>
                        <div className="p-5 bg-blue-500/20 rounded-2xl group-hover:scale-110 transition-transform">
                            <Users className="w-10 h-10 text-blue-400" />
                        </div>
                    </div>

                    {/* Emotion Distribution */}
                    <div className="glass p-8 rounded-3xl flex flex-col gap-8 flex-grow shadow-2xl">
                        <div className="flex items-center justify-between border-b border-white/5 pb-4">
                            <p className="text-slate-500 text-[10px] font-black uppercase tracking-[0.3em]">Emotion Analytics</p>
                            <Smile className="w-5 h-5 text-slate-600" />
                        </div>

                        <div className="flex flex-col gap-5 mt-2">
                            {data && Object.entries(data.emotion_stats).map(([emotion, count]) => (
                                <div key={emotion} className="flex flex-col gap-1.5">
                                    <div className="flex justify-between text-[9px] font-black">
                                        <span className="uppercase tracking-widest text-slate-400">{emotion}</span>
                                        <span className="tabular-nums opacity-60 font-bold">{count}</span>
                                    </div>
                                    <div className="h-2 bg-background/50 rounded-full overflow-hidden border border-white/5">
                                        <div
                                            className="h-full transition-all duration-1000 cubic-bezier(0.4, 0, 0.2, 1)"
                                            style={{
                                                width: `${(count / (Math.max(...Object.values(data.emotion_stats)) + 0.1)) * 100}%`,
                                                backgroundColor: `var(--${EMOTION_THEME_MAP[emotion as keyof typeof EMOTION_THEME_MAP] || 'amber'})`,
                                                boxShadow: `0 0 10px var(--${EMOTION_THEME_MAP[emotion as keyof typeof EMOTION_THEME_MAP] || 'amber'})`
                                            }}
                                        />
                                    </div>
                                </div>
                            ))}
                        </div>

                        <div className="mt-auto pt-8 border-t border-white/5 flex flex-col gap-2">
                            <p className="text-[9px] text-slate-600 font-black tracking-widest uppercase">Input: Real-Time IP MJPEG</p>
                            <p className="text-[9px] text-slate-600 font-black tracking-widest uppercase">Brain: OpenCV Deep Neural Net</p>
                        </div>
                    </div>
                </section>
            </div>

            {/* Connection Alert */}
            {error && (
                <div className="fixed bottom-12 left-1/2 -translate-x-1/2 glass px-8 py-4 rounded-full flex items-center gap-4 border-red-500/50 text-red-400 animate-pulse z-[100] shadow-[0_0_40px_rgba(239,68,68,0.2)]">
                    <AlertCircle className="w-5 h-5" />
                    <span className="text-sm font-black uppercase tracking-widest">{error}</span>
                </div>
            )}

            {/* Footer Branding */}
            <footer className="flex justify-between items-center text-[9px] text-slate-600 font-black uppercase tracking-[0.5em] mt-2 relative z-10 px-2 opacity-50">
                <span>© 2026 EXHIBITION_CORE // IP_WIFI_CAMERA</span>
                <div className="flex gap-6">
                    <span>STATUS: {isRunning ? 'SECURE_STREAM' : 'READY'}</span>
                    <span>LATENCY: ZERO_TARGET</span>
                    <span>BACKEND: PYTHON_311_AI</span>
                </div>
            </footer>
        </main>
    );
}

function StatusBadge({ icon, label, status }: { icon: any, label: string, status?: string }) {
    const isActive = status === 'Connected' || status === 'Running' || status === 'Streaming' || status === 'Online';
    const isError = status === 'Error' || status === 'Disconnected' || status?.includes('Lost');

    return (
        <div className={`glass px-5 py-3 rounded-2xl flex items-center gap-4 border transition-all duration-500 ${isActive ? 'border-green-500/20 shadow-[0_0_10px_rgba(34,197,94,0.1)]' : isError ? 'border-red-500/20' : 'border-slate-500/20'}`}>
            <div className={isActive ? 'text-green-400' : isError ? 'text-red-400' : 'text-slate-400'}>{icon}</div>
            <div className="flex flex-col">
                <span className="text-[9px] text-slate-600 font-black uppercase leading-none tracking-tighter">{label}</span>
                <span className="text-xs font-bold text-slate-200 mt-1 leading-tight">{status || "..."}</span>
            </div>
            <div className={`w-2 h-2 rounded-full ${isActive ? 'bg-green-500 shadow-[0_0_8px_#22c55e]' : isError ? 'bg-red-500' : 'bg-slate-700'} ${isActive ? 'animate-pulse' : ''}`} />
        </div>
    );
}
