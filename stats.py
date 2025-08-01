import csv
import pandas as pd
from collections import defaultdict, Counter
from datetime import datetime, timedelta
import os

class StatsAnalyzer:
    def __init__(self, log_file="data/logs.csv"):
        self.log_file = log_file
    
    def load_data(self):
        """Load data from CSV into pandas DataFrame"""
        if not os.path.exists(self.log_file):
            return pd.DataFrame()
        return pd.read_csv(self.log_file, parse_dates=['timestamp'])
    
    def get_site_stats(self):
        """Get comprehensive stats for all sites"""
        df = self.load_data()
        if df.empty:
            return {}
        
        stats = {}
        for url in df['url'].unique():
            site_data = df[df['url'] == url]
            
            total_checks = len(site_data)
            failed_checks = len(site_data[site_data['status'] == False])
            success_rate = ((total_checks - failed_checks) / total_checks * 100) if total_checks > 0 else 0
            
            avg_latency = site_data['latency_ms'].mean()
            max_latency = site_data['latency_ms'].max()
            min_latency = site_data['latency_ms'].min()
            
            unstable_count = len(site_data[site_data['unstable'] == True])
            
            stats[url] = {
                'total_checks': total_checks,
                'failed_checks': failed_checks,
                'success_rate': round(success_rate, 2),
                'avg_latency': round(avg_latency, 2) if pd.notna(avg_latency) else 0,
                'max_latency': max_latency if pd.notna(max_latency) else 0,
                'min_latency': min_latency if pd.notna(min_latency) else 0,
                'unstable_count': unstable_count,
                'last_check': site_data['timestamp'].max()
            }
        
        return stats
    
    def get_most_failed_site(self):
        """Get the site with the most failures"""
        stats = self.get_site_stats()
        if not stats:
            return None
        
        most_failed = max(stats.items(), key=lambda x: x[1]['failed_checks'])
        return most_failed[0], most_failed[1]['failed_checks']
    
    def get_average_downtime(self):
        """Calculate average downtime across all sites"""
        stats = self.get_site_stats()
        if not stats:
            return 0
        
        total_success_rate = sum(s['success_rate'] for s in stats.values())
        avg_success_rate = total_success_rate / len(stats)
        return round(100 - avg_success_rate, 2)
    
    def get_slowest_site(self):
        """Get the site with highest average latency"""
        stats = self.get_site_stats()
        if not stats:
            return None
        
        slowest = max(stats.items(), key=lambda x: x[1]['avg_latency'])
        return slowest[0], slowest[1]['avg_latency']
    
    def get_recent_incidents(self, hours=24):
        """Get recent incidents within specified hours"""
        df = self.load_data()
        if df.empty:
            return []
        
        cutoff_time = datetime.now() - timedelta(hours=hours)
        recent_data = df[df['timestamp'] > cutoff_time]
        incidents = recent_data[recent_data['status'] == False]
        
        return incidents[['timestamp', 'url', 'latency_ms']].to_dict('records')
    
    def print_summary(self):
        """Print a comprehensive stats summary"""
        stats = self.get_site_stats()
        
        if not stats:
            print("📊 No monitoring data available yet.")
            return
        
        print("\n" + "="*60)
        print("📊 UPTIME MONITORING STATS SUMMARY")
        print("="*60)
        
        # Overall stats
        most_failed = self.get_most_failed_site()
        avg_downtime = self.get_average_downtime()
        slowest = self.get_slowest_site()
        
        print(f"\n🔴 Most Failed Site: {most_failed[0]} ({most_failed[1]} failures)" if most_failed else "🔴 No failures recorded")
        print(f"⚡ Slowest Site: {slowest[0]} ({slowest[1]}ms avg)" if slowest else "⚡ No latency data")
        print(f"📈 Average Downtime: {avg_downtime}%")
        
        # Per-site breakdown
        print(f"\n📋 PER-SITE BREAKDOWN:")
        print("-" * 60)
        
        for url, site_stats in stats.items():
            status_emoji = "🟢" if site_stats['success_rate'] > 95 else "🟡" if site_stats['success_rate'] > 85 else "🔴"
            print(f"\n{status_emoji} {url}")
            print(f"   ✅ Success Rate: {site_stats['success_rate']}%")
            print(f"   📊 Total Checks: {site_stats['total_checks']}")
            print(f"   ❌ Failed Checks: {site_stats['failed_checks']}")
            print(f"   ⚡ Avg Latency: {site_stats['avg_latency']}ms")
            print(f"   ⚠️  Unstable Events: {site_stats['unstable_count']}")
        
        # Recent incidents
        incidents = self.get_recent_incidents()
        if incidents:
            print(f"\n🚨 RECENT INCIDENTS (Last 24h):")
            print("-" * 60)
            for incident in incidents[-5:]:  # Show last 5
                print(f"   {incident['timestamp']} - {incident['url']} ({incident['latency_ms']}ms)")
        
        print("="*60)
