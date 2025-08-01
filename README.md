# 🚀 Advanced Uptime Monitor

A comprehensive website monitoring system with real-time analytics, dependency tracking, alerts, and a beautiful web interface.

## ✨ Features

### 🔍 **Core Monitoring**
- Real-time website availability monitoring
- Response time tracking
- Intelligent scheduling based on site priority
- Historical status tracking with instability detection

### 📊 **Analytics & Stats**
- CSV logging of all monitoring events
- Comprehensive statistics (success rates, average latency, failure counts)
- Performance trends and historical analysis
- Site reliability scoring

### 🔗 **Dependency Analysis**
- Dependency graph creation using NetworkX
- Critical site identification
- Impact analysis for site failures
- Visual dependency mapping

### 🚨 **Alert System**
- **Email alerts** (SMTP support)
- **Telegram notifications** (Bot API)
- **Desktop notifications** (Linux/macOS)
- Smart rate limiting to prevent spam
- Status change alerts (down/recovered/unstable)

### 🌐 **Web Dashboard**
- Beautiful, responsive Flask web interface
- Real-time monitoring dashboard
- Interactive charts and graphs
- Live status indicators
- Recent incidents tracking

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install requests pandas networkx matplotlib flask plyer
```

### 2. Configure Sites
Edit `sites.json` to add your websites:
```json
[
  {
    "url": "https://your-website.com",
    "priority": 1
  }
]
```

### 3. Configure Alerts (Optional)
Edit `config.json` for email/Telegram alerts:
```json
{
  "alerts": {
    "email": {
      "enabled": true,
      "smtp_server": "smtp.gmail.com",
      "smtp_port": 587,
      "username": "your-email@gmail.com",
      "password": "your-app-password",
      "to_email": "alerts@yourdomain.com"
    },
    "telegram": {
      "enabled": true,
      "bot_token": "YOUR_BOT_TOKEN",
      "chat_id": "YOUR_CHAT_ID"
    }
  }
}
```

### 4. Run the Monitor
```bash
python main.py
```

### 5. View Web Dashboard
```bash
python web_app.py
```
Then visit: http://localhost:5000

## 📋 CLI Tools

```bash
# View comprehensive statistics
python cli.py stats

# Analyze dependencies
python cli.py deps

# Generate dependency graph visualization
python cli.py graph
```

## 📁 Project Structure

```
uptime/
├── main.py              # Main monitoring loop
├── monitor.py           # Website checking logic
├── scheduler.py         # Priority-based scheduling
├── history.py           # Status history tracking
├── logger.py            # CSV logging functionality
├── stats.py             # Statistics and analytics
├── alerts.py            # Alert system (email/telegram/desktop)
├── dependencies.py      # Dependency graph analysis
├── web_app.py          # Flask web interface
├── cli.py              # Command-line tools
├── sites.json          # Site configuration
├── config.json         # Alert configuration
├── data/
│   ├── logs.csv        # Monitoring logs
│   └── dependency_graph.png  # Generated graph
└── templates/
    └── dashboard.html   # Web dashboard template
```

## 🔧 Configuration

### Site Priority Levels
- **Priority 1**: Critical sites (checked every 60 seconds)
- **Priority 2**: Important sites (checked every 30 seconds) 
- **Priority 5**: Regular sites (checked every 12 seconds)

### Alert Types
- **🔴 Site Down**: Immediate notification when site becomes unreachable
- **⚠️ Site Unstable**: Alert when 3+ failures occur in recent history
- **✅ Site Recovered**: Notification when site comes back online

### Dependencies
Sites are automatically analyzed for dependencies based on:
- Domain relationships (subdomains, same base domain)
- Priority levels (higher priority sites often depend on infrastructure)
- Manual dependency configuration

## 📊 Dashboard Features

The web dashboard provides:
- **Live Status**: Real-time site status with response times
- **Analytics**: Success rates, total checks, failure counts
- **Trends**: 24-hour success rate and latency charts
- **Incidents**: Recent downtime events
- **Dependencies**: Critical site analysis
- **Auto-refresh**: Updates every 30 seconds

## 🚨 Alert Setup

### Email Alerts
1. Enable 2FA on your Gmail account
2. Generate an app password
3. Update `config.json` with your credentials

### Telegram Alerts
1. Create a bot using @BotFather
2. Get your chat ID from @userinfobot
3. Update `config.json` with bot token and chat ID

### Desktop Notifications
- **Linux**: Uses `notify-send` (pre-installed on most distributions)
- **macOS**: Uses built-in notification system
- **Windows**: Not currently supported

## 🤝 Contributing

Contributions welcome! Please read our contributing guidelines and submit pull requests.

## 📝 License

MIT License - see LICENSE file for details.

---

**Made with ❤️ for reliable website monitoring**
