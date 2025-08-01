#!/usr/bin/env python3

import argparse
import sys
import os
from stats import StatsAnalyzer
from dependencies import DependencyGraph

def main():
    parser = argparse.ArgumentParser(description='Uptime Monitor CLI Tools')
    parser.add_argument('command', choices=['stats', 'deps', 'graph'], 
                       help='Command to run: stats (show statistics), deps (dependency analysis), graph (generate dependency graph)')
    
    args = parser.parse_args()
    
    if args.command == 'stats':
        stats_analyzer = StatsAnalyzer()
        stats_analyzer.print_summary()
    
    elif args.command == 'deps':
        dependency_graph = DependencyGraph()
        dependency_graph.print_analysis()
    
    elif args.command == 'graph':
        dependency_graph = DependencyGraph()
        dependency_graph.visualize_graph()
        print("📊 Dependency graph generated!")

if __name__ == '__main__':
    main()
