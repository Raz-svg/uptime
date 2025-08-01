from flask import Flask, render_template, jsonify, request
import json
import pandas as pd
from stats import StatsAnalyzer
from dependencies import DependencyGraph
import os
from datetime import datetime, timedelta

app = Flask(__name__)

# Initialize components
stats_analyzer = StatsAnalyzer()
dependency_graph = DependencyGraph()

@app.route('/')
def dashboard():
    """Main dashboard page"""
    return render_template('dashboard.html')

@app.route('/api/stats')
def api_stats():
    """API endpoint for site statistics"""
    try:
        stats = stats_analyzer.get_site_stats()
        
        # Add summary metrics
        summary = {
            'total_sites': len(stats),
            'avg_success_rate': round(sum(s['success_rate'] for s in stats.values()) / len(stats), 2) if stats else 0,
            'total_checks': sum(s['total_checks'] for s in stats.values()),
            'total_failures': sum(s['failed_checks'] for s in stats.values())
        }
        
        most_failed = stats_analyzer.get_most_failed_site()
        slowest = stats_analyzer.get_slowest_site()
        
        return jsonify({
            'summary': summary,
            'sites': stats,
            'most_failed': most_failed,
            'slowest': slowest,
            'recent_incidents': stats_analyzer.get_recent_incidents(24)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/live')
def api_live():
    """API endpoint for live monitoring data"""
    try:
        # Get recent data (last 10 minutes)
        df = stats_analyzer.load_data()
        if df.empty:
            return jsonify({'sites': []})
        
        cutoff_time = datetime.now() - timedelta(minutes=10)
        recent_data = df[df['timestamp'] > cutoff_time]
        
        live_data = []
        for url in df['url'].unique():
            site_recent = recent_data[recent_data['url'] == url]
            if not site_recent.empty:
                latest = site_recent.iloc[-1]
                live_data.append({
                    'url': url,
                    'status': bool(latest['status']),
                    'latency': latest['latency_ms'],
                    'timestamp': latest['timestamp'].isoformat(),
                    'unstable': bool(latest['unstable'])
                })
        
        return jsonify({'sites': live_data})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/dependencies')
def api_dependencies():
    """API endpoint for dependency analysis"""
    try:
        critical_sites = dependency_graph.get_critical_sites()
        
        # Get dependency relationships
        relationships = []
        for node in dependency_graph.graph.nodes():
            dependents = dependency_graph.get_dependencies(node)
            dependencies = dependency_graph.get_dependents(node)
            
            if dependents or dependencies:
                relationships.append({
                    'site': node,
                    'dependents': dependents,
                    'dependencies': dependencies
                })
        
        return jsonify({
            'critical_sites': critical_sites,
            'relationships': relationships
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/chart-data')
def api_chart_data():
    """API endpoint for chart data"""
    try:
        df = stats_analyzer.load_data()
        if df.empty:
            return jsonify({'data': []})
        
        # Get last 24 hours of data
        cutoff_time = datetime.now() - timedelta(hours=24)
        recent_data = df[df['timestamp'] > cutoff_time]
        
        # Group by hour and URL
        recent_data['hour'] = recent_data['timestamp'].dt.floor('H')
        
        chart_data = []
        for url in recent_data['url'].unique():
            site_data = recent_data[recent_data['url'] == url]
            hourly_stats = site_data.groupby('hour').agg({
                'status': 'mean',  # Success rate
                'latency_ms': 'mean'  # Average latency
            }).reset_index()
            
            for _, row in hourly_stats.iterrows():
                chart_data.append({
                    'url': url,
                    'timestamp': row['hour'].isoformat(),
                    'success_rate': round(row['status'] * 100, 2),
                    'avg_latency': round(row['latency_ms'], 2)
                })
        
        return jsonify({'data': chart_data})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    os.makedirs('templates', exist_ok=True)
    
    print("🌐 Starting web interface...")
    print("📊 Dashboard will be available at: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
