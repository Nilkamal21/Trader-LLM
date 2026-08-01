import React, { useState, useEffect, useRef } from "react";
import "./App.css";

// --- INLINE SVG ICONS (0 DEPENDENCIES, 100% BUNDLE STABILITY) ---
const PlayIcon = () => (
  <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <polygon points="5 3 19 12 5 21 5 3" />
  </svg>
);

const PauseIcon = () => (
  <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <rect x="6" y="4" width="4" height="16" />
    <rect x="14" y="4" width="4" height="16" />
  </svg>
);

const ResetIcon = () => (
  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
    <path d="M21.5 2v6h-6M21.34 15.57a10 10 0 1 1-.57-8.38l5.67-5.67" />
  </svg>
);

const ActivityIcon = () => (
  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
    <polyline points="22 12 18 12 15 21 9 3 6 12 2 12" />
  </svg>
);

const NewsIcon = () => (
  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z" />
    <path d="M16 8h2M11 8h3M11 12h7M11 16h7M6 8v8" />
  </svg>
);

const LeaderboardIcon = () => (
  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2" />
  </svg>
);

const ChevronRightIcon = () => (
  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
    <polyline points="9 18 15 12 9 6" />
  </svg>
);

const AGENT_NAMES = {
  "llm_mike": "Momentum Mike",
  "llm_priya": "Contrarian Priya",
  "llm_raj": "Panic Raj",
  "llm_influencer": "Influencer Bot",
  "llm_mm": "Market Maker Max",
  "llm_whale": "Whale Fund",
  "noise_1": "Noise Trader 1",
  "noise_2": "Noise Trader 2"
};

// --- MAIN COMPONENT ---
function App() {
  const [isRunning, setIsRunning] = useState(false);
  const [currentPrice, setCurrentPrice] = useState(100.0);
  const [round, setRound] = useState(0);
  const [delay, setDelay] = useState(1.5);
  
  // Terminal activity feed & depth state
  const [activityLog, setActivityLog] = useState([]);
  const [bidsDepth, setBidsDepth] = useState([]);
  const [asksDepth, setAsksDepth] = useState([]);
  
  // Tabs Navigation
  const [activeTab, setActiveTab] = useState("live");
  const [analytics, setAnalytics] = useState({
    avg_herding: 0.0,
    herding_series: [],
    news_volatility: { before: 0.0, after: 0.0, ratio: 1.0, events_count: 0 },
    drawdown: { max_drawdown_pct: 0.0, peak_price: 100.0, trough_price: 100.0, recovery_rounds: 0, status: "No drawdown detected", peak_round: 0, trough_round: 0 }
  });

  // Historical states
  const [prices, setPrices] = useState([100.0]);
  const [news, setNews] = useState([]);
  const [agents, setAgents] = useState({});
  const [selectedAgentId, setSelectedAgentId] = useState(null);
  
  // Book Spreads
  const [bestBid, setBestBid] = useState(null);
  const [bestAsk, setBestAsk] = useState(null);
  
  // Price trend flash animation
  const [priceTrend, setPriceTrend] = useState("neutral"); // "up" | "down" | "neutral"
  const prevPriceRef = useRef(100.0);
  
  const wsRef = useRef(null);

  // 1. Fetch initial state on mount (hydration)
  useEffect(() => {
    fetchInitialData();
    connectWebSocket();

    return () => {
      if (wsRef.current) {
        wsRef.current.close();
      }
    };
  }, []);

  const fetchInitialData = async () => {
    try {
      // Hydrate status
      const statusRes = await fetch("http://localhost:8000/api/status");
      const statusData = await statusRes.json();
      setIsRunning(statusData.is_running);
      setRound(statusData.round);
      setDelay(statusData.delay);
      
      // Hydrate history
      const historyRes = await fetch("http://localhost:8000/api/history");
      const historyData = await historyRes.json();
      
      if (historyData.prices && historyData.prices.length > 0) {
        setPrices(historyData.prices);
        const lastPrice = historyData.prices[historyData.prices.length - 1];
        setCurrentPrice(lastPrice);
        prevPriceRef.current = lastPrice;
      }
      
      if (historyData.logs && historyData.logs.length > 0) {
        // Recover news items and agent portfolio values and construct activity log from logs
        const recoveredNews = [];
        const recoveredActivityLog = [];
        
        historyData.logs.forEach(log => {
          // Recover news
          if (log.news) {
            const n = log.news;
            recoveredNews.unshift(n);
            recoveredActivityLog.unshift({
              type: "news",
              text: n.headline,
              sentiment: n.sentiment,
              round: log.round,
              timestamp: "Historical"
            });
          }
          
          // Recover trades
          if (log.round_trades && log.round_trades.length > 0) {
            log.round_trades.forEach(t => {
              const buyer = AGENT_NAMES[t.buyer_id] || t.buyer_id;
              const seller = AGENT_NAMES[t.seller_id] || t.seller_id;
              const text = `${buyer} bought ${t.quantity} shares from ${seller} at $${t.price.toFixed(2)}`;
              recoveredActivityLog.unshift({
                type: "trade",
                text: text,
                price: t.price,
                quantity: t.quantity,
                round: log.round,
                timestamp: "Historical"
              });
            });
          }
        });
        
        setNews(recoveredNews);
        setActivityLog(recoveredActivityLog);

        // Recover last round's agent data
        const lastLog = historyData.logs[historyData.logs.length - 1];
        if (lastLog && lastLog.agents) {
          setAgents(lastLog.agents);
        } else {
          rehydrateDefaultAgents();
        }
      } else {
        rehydrateDefaultAgents();
      }
    } catch (error) {
      console.error("Error hydrating initial data:", error);
    }
  };

  const fetchAnalytics = async () => {
    try {
      const res = await fetch("http://localhost:8000/api/analytics");
      const data = await res.json();
      setAnalytics(data);
    } catch (e) {
      console.error("Error fetching analytics:", e);
    }
  };

  useEffect(() => {
    if (activeTab === "analytics") {
      fetchAnalytics();
    }
  }, [activeTab, round]);

  const rehydrateDefaultAgents = () => {
    // Initial hydration if history is empty
    const defaultAgents = {
      "llm_mike": { name: "Momentum Mike", cash: 10000, holdings: 100, portfolio_value: 20000, pnl: 0, last_reasoning: "Waiting for simulation to start." },
      "llm_priya": { name: "Contrarian Priya", cash: 10000, holdings: 100, portfolio_value: 20000, pnl: 0, last_reasoning: "Waiting for simulation to start." },
      "llm_raj": { name: "Panic Raj", cash: 10000, holdings: 100, portfolio_value: 20000, pnl: 0, last_reasoning: "Waiting for simulation to start." },
      "llm_influencer": { name: "Influencer Bot", cash: 10000, holdings: 100, portfolio_value: 20000, pnl: 0, last_reasoning: "Waiting for simulation to start." },
      "llm_mm": { name: "Market Maker Max", cash: 15000, holdings: 100, portfolio_value: 25000, pnl: 0, last_reasoning: "Waiting for simulation to start." },
      "llm_whale": { name: "Whale Fund", cash: 100000, holdings: 1000, portfolio_value: 200000, pnl: 0, last_reasoning: "Waiting for simulation to start." },
      "noise_1": { name: "Noise Trader 1", cash: 10000, holdings: 100, portfolio_value: 20000, pnl: 0, last_reasoning: "Trading according to predefined rule strategy." },
      "noise_2": { name: "Noise Trader 2", cash: 10000, holdings: 100, portfolio_value: 20000, pnl: 0, last_reasoning: "Trading according to predefined rule strategy." }
    };
    setAgents(defaultAgents);
  };

  // 2. Establish WebSocket stream connection
  const connectWebSocket = () => {
    if (wsRef.current && (wsRef.current.readyState === WebSocket.OPEN || wsRef.current.readyState === WebSocket.CONNECTING)) {
      console.log("[WS Client] Connection already active. Skipping duplicate open.");
      return;
    }
    const ws = new WebSocket("ws://localhost:8000/ws");
    wsRef.current = ws;

    ws.onopen = () => {
      console.log("[WS Client] Connected to FastAPI WebSocket");
    };

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      
      if (data.type === "connection_established") {
        console.log("[WS Client] Initial handshake snapshot received.");
        if (data.prices && data.prices.length > 0) {
          setPrices(data.prices);
          setCurrentPrice(data.current_price);
          prevPriceRef.current = data.current_price;
        }
        setIsRunning(data.is_running);
        setRound(data.round);
      } else if (data.type === "market_update") {
        // Set price history and dynamic color flashes
        setPrices(prev => [...prev, data.current_price]);
        setCurrentPrice(data.current_price);
        setRound(data.round);
        setBestBid(data.best_bid);
        setBestAsk(data.best_ask);
        setBidsDepth(data.bids_depth || []);
        setAsksDepth(data.asks_depth || []);
        setAgents(data.agents);

        // Calculate flash color based on price change
        if (data.current_price > prevPriceRef.current) {
          setPriceTrend("up");
        } else if (data.current_price < prevPriceRef.current) {
          setPriceTrend("down");
        } else {
          setPriceTrend("neutral");
        }
        prevPriceRef.current = data.current_price;

        // Clear trend flash after animation window
        setTimeout(() => setPriceTrend("neutral"), 1000);

        // Process news item into activityLog
        if (data.news && data.news.headline) {
          const n = data.news;
          const newsItem = {
            headline: n.headline,
            sentiment: n.sentiment,
            round: data.round
          };
          
          setNews(prev => {
            const exists = prev.some(item => item.round === data.round);
            if (!exists) {
              return [newsItem, ...prev];
            }
            return prev;
          });
          
          setActivityLog(prev => {
            const exists = prev.some(item => item.type === "news" && item.round === data.round);
            if (!exists) {
              return [{
                type: "news",
                text: n.headline,
                sentiment: n.sentiment,
                round: data.round,
                timestamp: new Date().toLocaleTimeString()
              }, ...prev];
            }
            return prev;
          });
        }

        // Process trades into activityLog
        if (data.round_trades && data.round_trades.length > 0) {
          data.round_trades.forEach(t => {
            const buyer = AGENT_NAMES[t.buyer_id] || t.buyer_id;
            const seller = AGENT_NAMES[t.seller_id] || t.seller_id;
            const text = `${buyer} bought ${t.quantity} shares from ${seller} at $${t.price.toFixed(2)}`;
            setActivityLog(prev => [{
              type: "trade",
              text: text,
              price: t.price,
              quantity: t.quantity,
              round: data.round,
              timestamp: new Date().toLocaleTimeString()
            }, ...prev]);
          });
        }
      }
    };

    ws.onclose = () => {
      console.log("[WS Client] WebSocket closed. Reconnecting in 3s...");
      setTimeout(connectWebSocket, 3000);
    };

    ws.onerror = (error) => {
      console.error("[WS Client] Connection error:", error);
    };
  };

  // 3. Simulation REST API Triggers
  const startSim = async () => {
    try {
      const res = await fetch("http://localhost:8000/api/start", { method: "POST" });
      const data = await res.json();
      if (data.status === "started" || data.status === "already_running") {
        setIsRunning(true);
      }
    } catch (e) {
      console.error("Start sim error:", e);
    }
  };

  const pauseSim = async () => {
    try {
      const res = await fetch("http://localhost:8000/api/pause", { method: "POST" });
      const data = await res.json();
      if (data.status === "paused" || data.status === "already_paused") {
        setIsRunning(false);
      }
    } catch (e) {
      console.error("Pause sim error:", e);
    }
  };

  const resetSim = async () => {
    try {
      const res = await fetch("http://localhost:8000/api/reset", { method: "POST" });
      const data = await res.json();
      if (data.status === "reset") {
        setIsRunning(false);
        setRound(0);
        setCurrentPrice(100.0);
        prevPriceRef.current = 100.0;
        setPrices([100.0]);
        setNews([]);
        setBestBid(null);
        setBestAsk(null);
        rehydrateDefaultAgents();
        setSelectedAgentId(null);
      }
    } catch (e) {
      console.error("Reset sim error:", e);
    }
  };

  const handleSpeedChange = async (e) => {
    const newSpeed = parseFloat(e.target.value);
    setDelay(newSpeed);
    try {
      await fetch("http://localhost:8000/api/speed", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ delay: newSpeed })
      });
    } catch (err) {
      console.error("Error updating speed:", err);
    }
  };

  // --- SVG CHART GENERATION MATH ---
  const renderChart = () => {
    const width = 800;
    const height = 300;
    const paddingLeft = 50;
    const paddingRight = 80;
    const paddingTop = 30;
    const paddingBottom = 40;

    const chartWidth = width - paddingLeft - paddingRight;
    const chartHeight = height - paddingTop - paddingBottom;

    // Calculate dynamic axis values
    const minVal = Math.min(...prices) * 0.995;
    const maxVal = Math.max(...prices) * 1.005;
    const range = maxVal - minVal || 1.0;

    const getX = (index) => {
      if (prices.length <= 1) return paddingLeft;
      return paddingLeft + (index / (prices.length - 1)) * chartWidth;
    };

    const getY = (price) => {
      return paddingTop + chartHeight - ((price - minVal) / range) * chartHeight;
    };

    // Construct path line strings
    let linePath = "";
    prices.forEach((price, idx) => {
      const x = getX(idx);
      const y = getY(price);
      if (idx === 0) {
        linePath += `M ${x} ${y}`;
      } else {
        linePath += ` L ${x} ${y}`;
      }
    });

    // Construct gradient area fill string
    let areaPath = "";
    if (prices.length > 0) {
      const startX = getX(0);
      const startY = getY(prices[0]);
      const endX = getX(prices.length - 1);
      const endY = getY(prices[prices.length - 1]);
      const bottomY = paddingTop + chartHeight;
      areaPath = `${linePath} L ${endX} ${bottomY} L ${startX} ${bottomY} Z`;
    }

    // Grid lines count (horizontal guidelines)
    const gridLines = [];
    const ticksCount = 4;
    for (let i = 0; i <= ticksCount; i++) {
      const val = minVal + (i / ticksCount) * range;
      const y = getY(val);
      gridLines.push({ y, val });
    }

    // Capture coordinate details for pulsating endpoints
    const lastX = getX(prices.length - 1);
    const lastY = getY(prices[prices.length - 1]);

    return (
      <svg className="chart-svg" viewBox={`0 0 ${width} ${height}`}>
        <defs>
          <linearGradient id="chart-gradient" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0%" stopColor="#6366f1" />
            <stop offset="100%" stopColor="#a855f7" />
          </linearGradient>
          <linearGradient id="area-gradient" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#6366f1" stopOpacity="0.25" />
            <stop offset="100%" stopColor="#6366f1" stopOpacity="0.0" />
          </linearGradient>
        </defs>

        {/* Horizontal grid lines */}
        {gridLines.map((line, idx) => (
          <g key={idx}>
            <line
              x1={paddingLeft}
              y1={line.y}
              x2={width - paddingRight}
              y2={line.y}
              className="chart-grid-line"
            />
            <text
              x={paddingLeft - 10}
              y={line.y}
              textAnchor="end"
              className="chart-axis-text"
              alignmentBaseline="middle"
            >
              ${line.val.toFixed(2)}
            </text>
          </g>
        ))}

        {/* Best Bid / Best Ask horizontal lines */}
        {bestBid && (
          <g>
            <line
              x1={paddingLeft}
              y1={getY(bestBid)}
              x2={width - paddingRight}
              y2={getY(bestBid)}
              className="chart-spread-line bid"
            />
            <text
              x={width - paddingRight + 5}
              y={getY(bestBid)}
              className="chart-spread-text bid"
            >
              Bid: ${bestBid.toFixed(2)}
            </text>
          </g>
        )}

        {bestAsk && (
          <g>
            <line
              x1={paddingLeft}
              y1={getY(bestAsk)}
              x2={width - paddingRight}
              y2={getY(bestAsk)}
              className="chart-spread-line ask"
            />
            <text
              x={width - paddingRight + 5}
              y={getY(bestAsk)}
              className="chart-spread-text ask"
            >
              Ask: ${bestAsk.toFixed(2)}
            </text>
          </g>
        )}

        {/* Shaded Area Fill */}
        {areaPath && <path d={areaPath} className="chart-area" />}

        {/* Price Trend Line */}
        {linePath && <path d={linePath} className="chart-line" />}

        {/* Current price endpoint dot */}
        {prices.length > 0 && (
          <g>
            <circle cx={lastX} cy={lastY} r={12} className="chart-dot-pulse" />
            <circle cx={lastX} cy={lastY} r={5} className="chart-dot" />
          </g>
        )}
      </svg>
    );
  };

  const renderHerdingChart = () => {
    const width = 800;
    const height = 240;
    const paddingLeft = 50;
    const paddingRight = 30;
    const paddingTop = 20;
    const paddingBottom = 30;

    const chartWidth = width - paddingLeft - paddingRight;
    const chartHeight = height - paddingTop - paddingBottom;

    const series = analytics.herding_series || [];

    const getX = (index) => {
      if (series.length <= 1) return paddingLeft;
      return paddingLeft + (index / (series.length - 1)) * chartWidth;
    };

    const getY = (val) => {
      return paddingTop + chartHeight - val * chartHeight;
    };

    let linePath = "";
    series.forEach((val, idx) => {
      const x = getX(idx);
      const y = getY(val);
      if (idx === 0) {
        linePath += `M ${x} ${y}`;
      } else {
        linePath += ` L ${x} ${y}`;
      }
    });

    let areaPath = "";
    if (series.length > 0) {
      const startX = getX(0);
      const endX = getX(series.length - 1);
      const bottomY = paddingTop + chartHeight;
      areaPath = `${linePath} L ${endX} ${bottomY} L ${startX} ${bottomY} Z`;
    }

    const gridTicks = [0.0, 0.25, 0.5, 0.75, 1.0];

    return (
      <svg className="chart-svg" viewBox={`0 0 ${width} ${height}`}>
        <defs>
          <linearGradient id="herding-gradient" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0%" stopColor="#f59e0b" />
            <stop offset="100%" stopColor="#ef4444" />
          </linearGradient>
          <linearGradient id="herding-area-gradient" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#f59e0b" stopOpacity="0.25" />
            <stop offset="100%" stopColor="#ef4444" stopOpacity="0.0" />
          </linearGradient>
        </defs>

        {/* Grid lines */}
        {gridTicks.map((tick, idx) => {
          const y = getY(tick);
          return (
            <g key={idx}>
              <line
                x1={paddingLeft}
                y1={y}
                x2={width - paddingRight}
                y2={y}
                className="chart-grid-line"
              />
              <text
                x={paddingLeft - 10}
                y={y}
                textAnchor="end"
                className="chart-axis-text"
                alignmentBaseline="middle"
              >
                {(tick * 100).toFixed(0)}%
              </text>
            </g>
          );
        })}

        {areaPath && <path d={areaPath} fill="url(#herding-area-gradient)" style={{ opacity: 0.15 }} />}
        {linePath && <path d={linePath} fill="none" stroke="url(#herding-gradient)" strokeWidth="2.5" />}

        {/* News event markers */}
        {news.map((item, idx) => {
          const rIdx = item.round - 1;
          if (rIdx >= 0 && rIdx < series.length) {
            const x = getX(rIdx);
            const y = getY(series[rIdx]);
            return (
              <g key={`news-dot-${idx}`}>
                <circle cx={x} cy={y} r={5} fill="#f59e0b" stroke="#ffffff" strokeWidth="1.5" style={{ cursor: "help" }} />
                <title>{`Round #${item.round}: ${item.headline}`}</title>
              </g>
            );
          }
          return null;
        })}
      </svg>
    );
  };

  const renderVolatilityComparison = () => {
    const beforeVal = analytics.news_volatility?.before || 0.0;
    const afterVal = analytics.news_volatility?.after || 0.0;
    
    const maxVal = Math.max(beforeVal, afterVal, 0.001);
    const beforeHeight = (beforeVal / maxVal) * 120; // max height 120px
    const afterHeight = (afterVal / maxVal) * 120;

    return (
      <div className="bar-chart-container">
        <div className="bar-col">
          <span className="bar-val">{(beforeVal * 100).toFixed(4)}%</span>
          <div className="bar-fill before" style={{ height: `${Math.max(beforeHeight, 5)}px` }}></div>
          <span className="bar-lbl">Pre-News</span>
        </div>
        <div className="bar-col">
          <span className="bar-val">{(afterVal * 100).toFixed(4)}%</span>
          <div className="bar-fill after" style={{ height: `${Math.max(afterHeight, 5)}px` }}></div>
          <span className="bar-lbl">Post-News</span>
        </div>
      </div>
    );
  };

  const selectedAgentDetails = selectedAgentId ? agents[selectedAgentId] : null;

  return (
    <div className="app-container">
      {/* HEADER SECTION */}
      <header className="dashboard-header">
        <div className="brand-section">
          <div className="brand-icon">S</div>
          <div>
            <h1>Stock LLM Simulation</h1>
            <div className="brand-subtitle">Multi-Agent Market Engine v2.0</div>
          </div>
        </div>

        <div className="header-widgets">
          <div className="price-widget">
            <div className="price-label">SIM Last Price</div>
            <div className={`price-value ${priceTrend}`}>
              ${currentPrice.toFixed(2)}
            </div>
          </div>

          <div className="info-badge">
            <span className="badge-val">#{round}</span>
            <span className="badge-lbl">Round</span>
          </div>

          <div className={`status-indicator ${isRunning ? "running" : "paused"}`}>
            <span className="dot"></span>
            <span>{isRunning ? "Running" : "Paused"}</span>
          </div>
        </div>
      </header>

      {/* TAB NAVIGATION */}
      <div className="tabs-container">
        <button
          className={`tab-btn ${activeTab === "live" ? "active" : ""}`}
          onClick={() => setActiveTab("live")}
        >
          <ActivityIcon /> Live Market Board
        </button>
        <button
          className={`tab-btn ${activeTab === "analytics" ? "active" : ""}`}
          onClick={() => setActiveTab("analytics")}
        >
          <LeaderboardIcon /> Research & Analytics
        </button>
      </div>

      {activeTab === "live" ? (
        <>
          {/* SIMULATION CONTROLS */}
          <section className="controls-container">
            <div className="control-buttons">
              {!isRunning ? (
                <button className="btn btn-primary" onClick={startSim}>
                  <PlayIcon /> Start Simulation
                </button>
              ) : (
                <button className="btn btn-secondary" onClick={pauseSim}>
                  <PauseIcon /> Pause
                </button>
              )}
              <button className="btn btn-danger" onClick={resetSim}>
                <ResetIcon /> Reset Board
              </button>
            </div>

            <div className="speed-control">
              <span>Step Delay: <strong>{delay.toFixed(1)}s</strong></span>
              <input
                type="range"
                min="0.5"
                max="5.0"
                step="0.5"
                value={delay}
                onChange={handleSpeedChange}
                className="speed-slider"
              />
            </div>
          </section>

          {/* THREE-COLUMN TERMINAL WORKSPACE */}
          <div className="terminal-grid">
            
            {/* COLUMN 1: MARKET ACTIVITY LOG & NEWS FEED */}
            <div className="card terminal-card">
              <div className="card-title">
                <span>Market Activity & News Feed</span>
                <span className="card-title-icon"><NewsIcon /></span>
              </div>
              <div className="terminal-feed">
                {activityLog.length === 0 ? (
                  <div className="news-empty">
                    No activity recorded. Start the simulation to watch news and trades stream live!
                  </div>
                ) : (
                  activityLog.map((log, idx) => (
                    <div key={idx} className={`terminal-log-item ${log.type} ${log.sentiment || ""}`}>
                      <div className="log-meta">
                        <span className="log-badge">{log.type.toUpperCase()}</span>
                        <span>Round #{log.round}</span>
                        <span className="log-time">{log.timestamp}</span>
                      </div>
                      <div className="log-text">
                        {log.type === "news" ? (
                          <span>📢 <strong>BREAKING NEWS:</strong> {log.text}</span>
                        ) : (
                          <span>🤝 <strong>{log.text}</strong></span>
                        )}
                      </div>
                    </div>
                  ))
                )}
              </div>
            </div>

            {/* COLUMN 2: PRICE CHART & ORDER BOOK DEPTH */}
            <div className="terminal-center-column">
              {/* PRICE CHART */}
              <div className="card price-chart-card">
                <div className="card-title">
                  <span>Market Price Chart (SIM)</span>
                  <span className="card-title-icon"><ActivityIcon /></span>
                </div>
                <div className="chart-container" style={{ height: "240px" }}>
                  {renderChart()}
                </div>
              </div>

              {/* LIMIT ORDER BOOK DEPTH */}
              <div className="card depth-card">
                <div className="card-title">
                  <span>Limit Order Book Depth</span>
                  <span className="card-title-icon"><LeaderboardIcon /></span>
                </div>
                <div className="depth-tables-container">
                  {/* BIDS SIDE */}
                  <div className="depth-side bids-side">
                    <div className="depth-side-header green-header">BIDS (BUY BIDS)</div>
                    <table className="depth-table">
                      <thead>
                        <tr>
                          <th>Price</th>
                          <th>Qty</th>
                        </tr>
                      </thead>
                      <tbody>
                        {bidsDepth.length === 0 ? (
                          <tr><td colSpan="2" className="empty-depth">No pending buy bids</td></tr>
                        ) : (
                          bidsDepth.slice(0, 5).map(([price, qty], i) => (
                            <tr key={i}>
                              <td className="bid-price">${parseFloat(price).toFixed(2)}</td>
                              <td className="bid-qty">{qty}</td>
                            </tr>
                          ))
                        )}
                      </tbody>
                    </table>
                  </div>

                  {/* ASKS SIDE */}
                  <div className="depth-side asks-side">
                    <div className="depth-side-header red-header">ASKS (SELL ASKS)</div>
                    <table className="depth-table">
                      <thead>
                        <tr>
                          <th>Price</th>
                          <th>Qty</th>
                        </tr>
                      </thead>
                      <tbody>
                        {asksDepth.length === 0 ? (
                          <tr><td colSpan="2" className="empty-depth">No pending sell asks</td></tr>
                        ) : (
                          asksDepth.slice(0, 5).map(([price, qty], i) => (
                            <tr key={i}>
                              <td className="ask-price">${parseFloat(price).toFixed(2)}</td>
                              <td className="ask-qty">{qty}</td>
                            </tr>
                          ))
                        )}
                      </tbody>
                    </table>
                  </div>
                </div>
              </div>
            </div>

            {/* COLUMN 3: AGENT REGISTRY & ACTIVE ORDERS */}
            <div className="card agents-terminal-card">
              <div className="card-title">
                <span>Agent Registry & Book Status</span>
                <span className="card-title-icon"><LeaderboardIcon /></span>
              </div>
              
              <div className="agents-terminal-list">
                {Object.entries(agents).map(([id, agent]) => {
                  const isSelected = selectedAgentId === id;
                  
                  // Compute agent status
                  const hasBids = agent.bids && agent.bids.length > 0;
                  const hasAsks = agent.asks && agent.asks.length > 0;
                  let status = "HOLDING";
                  let statusClass = "status-holding";
                  if (hasBids && hasAsks) {
                    status = "MAKING";
                    statusClass = "status-making";
                  } else if (hasBids) {
                    status = "BUYING";
                    statusClass = "status-buying";
                  } else if (hasAsks) {
                    status = "SELLING";
                    statusClass = "status-selling";
                  }

                  return (
                    <div 
                      key={id}
                      className={`agent-terminal-card-item ${isSelected ? "selected" : ""}`}
                      onClick={() => setSelectedAgentId(isSelected ? null : id)}
                    >
                      <div className="agent-terminal-header">
                        <div className="agent-terminal-identity">
                          <div className="agent-avatar">
                            {agent.name.split(" ").map(n => n[0]).join("")}
                          </div>
                          <div>
                            <span className="agent-name">{agent.name}</span>
                            <div className={`agent-status-tag ${statusClass}`}>{status}</div>
                          </div>
                        </div>
                        <span className={`agent-pnl ${agent.pnl > 0 ? "profit" : agent.pnl < 0 ? "loss" : "zero"}`}>
                          {agent.pnl > 0 ? "+" : ""}${agent.pnl.toFixed(2)}
                        </span>
                      </div>

                      <div className="agent-terminal-stats">
                        <div>Cash: <strong>${agent.cash.toLocaleString("en-US", { maximumFractionDigits: 0 })}</strong></div>
                        <div>Holdings: <strong>{agent.holdings} shs</strong></div>
                      </div>

                      {/* ACTIVE ORDERS */}
                      <div className="agent-active-orders">
                        <span className="orders-lbl">Pending Book Orders:</span>
                        <div className="orders-list">
                          {agent.bids && agent.bids.map((b, i) => (
                            <span key={`b-${i}`} className="order-tag buy">BUY {b.qty} @ ${b.price.toFixed(2)}</span>
                          ))}
                          {agent.asks && agent.asks.map((a, i) => (
                            <span key={`a-${i}`} className="order-tag sell">SELL {a.qty} @ ${a.price.toFixed(2)}</span>
                          ))}
                          {!hasBids && !hasAsks && (
                            <span className="order-tag idle">Idle (No Bids/Asks)</span>
                          )}
                        </div>
                      </div>
                    </div>
                  );
                })}
              </div>

              {/* SELECTED AGENT REASONING BOX */}
              {selectedAgentDetails && (
                <div className="detail-panel agent-reasoning-terminal-panel">
                  <div className="detail-header">
                    {selectedAgentDetails.name} — Reasoning
                  </div>
                  <div className="detail-text">
                    {selectedAgentDetails.last_reasoning}
                  </div>
                </div>
              )}
          </div>
        </div>
      </>
      ) : (
        <div className="analytics-container">
          {/* METRICS SUMMARY ROW */}
          <div className="metrics-summary-row">
            <div className="metric-card">
              <span className="metric-card-title">Average Herding Index</span>
              <span className="metric-card-value">{(analytics.avg_herding * 100).toFixed(1)}%</span>
              <span className="metric-card-sub">Decision correlation across rounds</span>
            </div>

            <div className="metric-card">
              <span className="metric-card-title">News Volatility Ratio</span>
              <span className="metric-card-value">{analytics.news_volatility.ratio.toFixed(2)}x</span>
              <span className="metric-card-sub">Post-News vs Pre-News price return std dev</span>
            </div>

            <div className="metric-card">
              <span className="metric-card-title">Max Peak-to-Trough Drawdown</span>
              <span className="metric-card-value">{analytics.drawdown.max_drawdown_pct.toFixed(2)}%</span>
              <span className="metric-card-sub">Peak: ${analytics.drawdown.peak_price.toFixed(2)} → Trough: ${analytics.drawdown.trough_price.toFixed(2)}</span>
            </div>

            <div className="metric-card">
              <span className="metric-card-title">Recovery Timeline</span>
              <span className="metric-card-value">{analytics.drawdown.recovery_rounds} rounds</span>
              <span className="metric-card-sub">{analytics.drawdown.status}</span>
            </div>
          </div>

          {/* CHARTS GRID */}
          <div className="analytics-charts-grid">
            <div className="card">
              <div className="card-title">
                <span>Herding Index Timeline (%)</span>
                <span className="card-title-icon"><ActivityIcon /></span>
              </div>
              <div className="chart-container">
                {analytics.herding_series.length === 0 ? (
                  <div className="news-empty">No trading history available. Run rounds to generate herding patterns.</div>
                ) : (
                  renderHerdingChart()
                )}
              </div>
            </div>

            <div className="card">
              <div className="card-title">
                <span>Volatility Shift around News</span>
                <span className="card-title-icon"><NewsIcon /></span>
              </div>
              <div style={{ padding: "16px" }}>
                {analytics.news_volatility.events_count === 0 ? (
                  <div className="news-empty">No news events injected yet. Run more rounds to trigger macro impacts.</div>
                ) : (
                  <>
                    {renderVolatilityComparison()}
                    <div style={{ fontSize: "0.75rem", color: "#64748b", marginTop: "12px", textAlign: "center" }}>
                      Based on {analytics.news_volatility.events_count} generated news events (Window: 4 rounds)
                    </div>
                  </>
                )}
              </div>
            </div>
          </div>

          {/* NEW SECTION: AGENT PERFORMANCE LEDGER */}
          <div className="card analytics-leaderboard-card">
            <div className="card-title">
              <span>Agent Performance & Profitability Ledger</span>
              <span className="card-title-icon"><LeaderboardIcon /></span>
            </div>
            <div style={{ padding: "16px", overflowX: "auto" }}>
              {Object.keys(agents).length === 0 ? (
                <div className="news-empty">No agent data available. Run the simulation to compile results.</div>
              ) : (
                <table className="analytics-ledger-table">
                  <thead>
                    <tr>
                      <th style={{ width: "80px", textAlign: "center" }}>Rank</th>
                      <th>Agent Name</th>
                      <th>Cash Balance</th>
                      <th>Holdings</th>
                      <th>Total Portfolio Value</th>
                      <th style={{ textAlign: "right" }}>Net Profit (P&L)</th>
                    </tr>
                  </thead>
                  <tbody>
                    {Object.values(agents)
                      .sort((a, b) => b.pnl - a.pnl)
                      .map((agent, index) => {
                        const rankEmoji = index === 0 ? "🥇" : index === 1 ? "🥈" : index === 2 ? "🥉" : `${index + 1}`;
                        return (
                          <tr key={index} className={index === 0 ? "top-performer" : ""}>
                            <td className="ledger-rank">{rankEmoji}</td>
                            <td className="ledger-name">
                              <strong>{agent.name}</strong>
                            </td>
                            <td className="ledger-val">${agent.cash.toLocaleString("en-US", { minimumFractionDigits: 0, maximumFractionDigits: 0 })}</td>
                            <td className="ledger-val">{agent.holdings} shs</td>
                            <td className="ledger-val"><strong>${agent.portfolio_value.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}</strong></td>
                            <td className={`ledger-pnl ${agent.pnl > 0 ? "profit" : agent.pnl < 0 ? "loss" : "zero"}`} style={{ textAlign: "right" }}>
                              {agent.pnl > 0 ? "+" : ""}${agent.pnl.toFixed(2)}
                            </td>
                          </tr>
                        );
                      })}
                  </tbody>
                </table>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
