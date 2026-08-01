# Frontend Source Directory

This directory contains the core React files and stylesheet declarations for the Stock Trading Terminal Dashboard.

---

## 📄 File Directory

- **[App.jsx](App.jsx)**: The central dashboard controller containing:
  - WebSocket connection establishment and automatic reconnect hooks.
  - State hooks managing price series, active agents list, order depth queues, and unified activity logs.
  - Custom React render functions for charts (`renderChart()`, `renderHerdingChart()`, `renderVolatilityComparison()`).
  - Terminal-grid UI markup.
- **[App.css](App.css)**: Holds all layout styling, digital LED tickers, green/red depth tables, monospace logs, and active status tags.
- **[index.css](index.css)**: Configures root HTML styling, including Space Mono fonts, flat custom scrollbars, and retro scanline visual grids.
- **[main.jsx](main.jsx)**: Directs the ReactDOM bundler to mount the `App` component onto the main page skeleton.
