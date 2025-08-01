import time
import json
from scheduler import Scheduler
from monitor import check_website
from history import SiteHistory
from logger import CSVLogger
from stats import StatsAnalyzer
from alerts import AlertSystem
from dependencies import DependencyGraph

# Initialize all components
scheduler = Scheduler()
history = SiteHistory()
logger = CSVLogger()
stats_analyzer = StatsAnalyzer()
dependency_graph = DependencyGraph()

# Load configuration
try:
    with open("config.json") as f:
        config = json.load(f)
        alert_system = AlertSystem(config.get('alerts', {}))
except FileNotFoundError:
    print("⚠️ Config file not found, using default settings")
    alert_system = AlertSystem()

# Track previous status for alerting
previous_status = {}
check_count = 0  # Initialize check counter

# Load sites
with open("sites.json") as f:
    sites = json.load(f)

# Schedule first check for each site
now = time.time()
for site in sites:
    scheduler.add(now, site["url"], site["priority"])

# Main monitoring loop
while True:
    try:
        next_check = scheduler.peek()
        now = time.time()

        if next_check is None or now < next_check:
            time.sleep(1)
            continue

        timestamp, priority, url = scheduler.pop()
        status, latency = check_website(url)

        # Update history and get stability info
        history.update(url, status)
        unstable = history.is_unstable(url)
        
        # Log to CSV
        logger.log(url, status, latency, unstable)
        
        # Check for status changes and send alerts
        prev_status = previous_status.get(url, True)  # Default to True (up)
        
        if status != prev_status:
            if not status:  # Site went down
                alert_system.alert_site_down(url, latency)
                
                # Analyze dependency impact
                try:
                    impact = dependency_graph.analyze_impact(url)
                    if impact['impact_level'] > 0:
                        print(f"🔗 DEPENDENCY ALERT: {url} failure may affect {impact['impact_level']} dependent sites")
                except Exception as e:
                    print(f"⚠️ Error analyzing dependencies: {e}")
            
            elif status and not prev_status:  # Site recovered
                alert_system.alert_site_recovered(url)
        
        # Check for instability alerts
        if unstable and not previous_status.get(f"{url}_unstable", False):
            alert_system.alert_site_unstable(url)
            previous_status[f"{url}_unstable"] = True
        elif not unstable:
            previous_status[f"{url}_unstable"] = False
        
        previous_status[url] = status

        msg = f"[{time.strftime('%H:%M:%S')}] {'✅' if status else '❌'} {url}"
        if latency:
            msg += f" — {int(latency)}ms"
        if unstable:
            msg += " — ⚠️ UNSTABLE"

        print(msg)

        # Re-schedule based on priority
        delay = 30 if not status else 60 / priority  # Failed sites = check faster
        scheduler.add(now + delay, url, priority)

        # Print stats summary every 100 checks (optional)
        check_count += 1

        if check_count % 100 == 0:
            try:
                print(f"\n{'='*60}")
                print(f"📊 STATS SUMMARY (After {check_count} checks)")
                stats_analyzer.print_summary()
                dependency_graph.print_analysis()
                print(f"{'='*60}\n")
            except Exception as e:
                print(f"⚠️ Error generating stats: {e}")
    
    except KeyboardInterrupt:
        print("\n🛑 Monitoring stopped by user")
        break
    except Exception as e:
        print(f"⚠️ Unexpected error in main loop: {e}")
        print("🔄 Continuing monitoring...")
        time.sleep(5)  # Wait a bit before continuing
