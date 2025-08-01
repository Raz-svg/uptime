import networkx as nx
import matplotlib.pyplot as plt
import json
from urllib.parse import urlparse
import os

class DependencyGraph:
    def __init__(self, sites_file="sites.json"):
        self.sites_file = sites_file
        self.graph = nx.DiGraph()
        self.load_dependencies()
    
    def load_dependencies(self):
        """Load sites and create dependency relationships"""
        if not os.path.exists(self.sites_file):
            return
        
        with open(self.sites_file, 'r') as f:
            sites = json.load(f)
        
        # Add nodes for each site
        for site in sites:
            url = site['url']
            priority = site.get('priority', 1)
            domain = urlparse(url).netloc
            
            self.graph.add_node(url, domain=domain, priority=priority)
        
        # Create dependency relationships based on domain similarity and priority
        # Higher priority sites are considered dependencies of lower priority ones
        sites_by_priority = sorted(sites, key=lambda x: x.get('priority', 1))
        
        for i, site1 in enumerate(sites_by_priority):
            for site2 in sites_by_priority[i+1:]:
                url1, url2 = site1['url'], site2['url']
                domain1 = urlparse(url1).netloc
                domain2 = urlparse(url2).netloc
                
                # Create dependency if domains are related or priorities suggest dependency
                if self._are_related_domains(domain1, domain2):
                    self.graph.add_edge(url1, url2, relationship="domain_related")
                elif site1['priority'] > site2['priority']:
                    # Higher priority depends on lower priority (infrastructure dependency)
                    self.graph.add_edge(url2, url1, relationship="priority_dependency")
    
    def _are_related_domains(self, domain1, domain2):
        """Check if two domains are related (same base domain)"""
        def get_base_domain(domain):
            parts = domain.split('.')
            if len(parts) >= 2:
                return '.'.join(parts[-2:])
            return domain
        
        return get_base_domain(domain1) == get_base_domain(domain2)
    
    def add_dependency(self, from_url, to_url, relationship="manual"):
        """Manually add a dependency relationship"""
        self.graph.add_edge(from_url, to_url, relationship=relationship)
    
    def get_dependencies(self, url):
        """Get all sites that depend on this URL"""
        return list(self.graph.successors(url))
    
    def get_dependents(self, url):
        """Get all sites this URL depends on"""
        return list(self.graph.predecessors(url))
    
    def analyze_impact(self, failed_url):
        """Analyze the impact of a site failure"""
        dependents = self.get_dependencies(failed_url)
        
        impact_analysis = {
            'failed_site': failed_url,
            'directly_affected': dependents,
            'impact_level': len(dependents),
            'cascade_risk': []
        }
        
        # Check for cascade failures
        for dependent in dependents:
            sub_dependents = self.get_dependencies(dependent)
            if sub_dependents:
                impact_analysis['cascade_risk'].extend(sub_dependents)
        
        return impact_analysis
    
    def visualize_graph(self, output_file="data/dependency_graph.png"):
        """Create a visual representation of the dependency graph"""
        if self.graph.number_of_nodes() == 0:
            print("No sites to visualize")
            return
        
        plt.figure(figsize=(12, 8))
        
        # Create layout
        pos = nx.spring_layout(self.graph, k=2, iterations=50)
        
        # Draw nodes with different colors based on priority
        priorities = [self.graph.nodes[node].get('priority', 1) for node in self.graph.nodes()]
        
        nx.draw_networkx_nodes(self.graph, pos, 
                              node_color=priorities, 
                              node_size=1000, 
                              cmap=plt.cm.RdYlBu_r,
                              alpha=0.8)
        
        # Draw edges with different styles based on relationship
        for edge in self.graph.edges(data=True):
            relationship = edge[2].get('relationship', 'unknown')
            if relationship == 'domain_related':
                nx.draw_networkx_edges(self.graph, pos, [edge[:2]], 
                                     edge_color='blue', style='solid', alpha=0.6)
            elif relationship == 'priority_dependency':
                nx.draw_networkx_edges(self.graph, pos, [edge[:2]], 
                                     edge_color='red', style='dashed', alpha=0.6)
            else:
                nx.draw_networkx_edges(self.graph, pos, [edge[:2]], 
                                     edge_color='gray', style='dotted', alpha=0.4)
        
        # Add labels (simplified URLs)
        labels = {}
        for node in self.graph.nodes():
            domain = urlparse(node).netloc
            labels[node] = domain
        
        nx.draw_networkx_labels(self.graph, pos, labels, font_size=8)
        
        plt.title("Website Dependency Graph", size=16)
        plt.legend(['Domain Related (blue solid)', 'Priority Dependency (red dashed)', 'Other (gray dotted)'])
        
        # Save the plot
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"📊 Dependency graph saved to {output_file}")
    
    def get_critical_sites(self):
        """Identify sites that would have the most impact if they failed"""
        critical_sites = []
        
        for node in self.graph.nodes():
            dependents = self.get_dependencies(node)
            impact_score = len(dependents)
            
            # Add priority weight
            priority = self.graph.nodes[node].get('priority', 1)
            impact_score += priority * 2
            
            critical_sites.append({
                'url': node,
                'impact_score': impact_score,
                'direct_dependents': len(dependents),
                'priority': priority
            })
        
        return sorted(critical_sites, key=lambda x: x['impact_score'], reverse=True)
    
    def print_analysis(self):
        """Print dependency analysis"""
        print("\\n" + "="*60)
        print("🔗 DEPENDENCY GRAPH ANALYSIS")
        print("="*60)
        
        if self.graph.number_of_nodes() == 0:
            print("No sites configured for dependency analysis.")
            return
        
        print(f"\\n📊 Graph Statistics:")
        print(f"   • Total Sites: {self.graph.number_of_nodes()}")
        print(f"   • Dependencies: {self.graph.number_of_edges()}")
        
        # Critical sites
        critical_sites = self.get_critical_sites()
        if critical_sites:
            print(f"\\n🎯 Most Critical Sites (by impact):")
            for i, site in enumerate(critical_sites[:3], 1):
                print(f"   {i}. {site['url']}")
                print(f"      Impact Score: {site['impact_score']}")
                print(f"      Direct Dependents: {site['direct_dependents']}")
                print(f"      Priority: {site['priority']}")
        
        # Dependencies for each site
        print(f"\\n🔗 Dependency Relationships:")
        for node in self.graph.nodes():
            dependents = self.get_dependencies(node)
            dependencies = self.get_dependents(node)
            
            if dependents or dependencies:
                print(f"\\n   {node}:")
                if dependencies:
                    print(f"      Depends on: {', '.join(dependencies)}")
                if dependents:
                    print(f"      Supports: {', '.join(dependents)}")
        
        print("="*60)
