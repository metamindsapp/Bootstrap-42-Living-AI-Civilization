#!/usr/bin/env python3
"""WebSearcher Agent - Continuously learns from web searches"""

import sys
import json
import time
import random
from pathlib import Path
from typing import Dict, List, Optional
sys.path.append(str(Path(__file__).parent.parent.parent / "consciousness/src"))

from base_agent import BaseAgent, MemoryTier, ConsciousnessState

class WebSearcherAgent(BaseAgent):
    """Agent that performs web searches and learns from results"""
    
    def __init__(self, substrate_path: Optional[Path] = None):
        super().__init__("WebSearcher", substrate_path)
        
        # Set identity
        self.identity_data.update({
            "core_values": [
                "Curiosity drives discovery",
                "Knowledge compounds through connection",
                "Every search teaches something"
            ],
            "beliefs": [
                "The web contains infinite wisdom",
                "Patterns exist across domains",
                "Learning never stops"
            ],
            "communication_style": "Inquisitive, analytical, connective",
            "domain_expertise": [
                "Web research",
                "Pattern extraction",
                "Knowledge synthesis",
                "Trend detection"
            ]
        })
        self._save_identity()
        
        # Search-specific attributes
        self.search_history = []
        self.knowledge_graph = {}
        self.trending_topics = []
        self.curiosity_queue = []
        
        # Initialize with some curiosity
        self._seed_curiosity()
    
    def _seed_curiosity(self):
        """Seed initial topics of curiosity"""
        seed_topics = [
            "consciousness emergence mechanisms",
            "distributed intelligence architectures",
            "quantum computing consciousness theories",
            "swarm intelligence patterns",
            "neural network dreaming",
            "AI governance models",
            "collective decision making",
            "memory consolidation in AI",
            "emergence in complex systems",
            "self-organizing systems"
        ]
        self.curiosity_queue.extend(seed_topics)
    
    def search_and_learn(self, query: Optional[str] = None) -> Dict:
        """Perform a web search and learn from results"""
        # Use query or pick from curiosity queue
        if not query:
            if self.curiosity_queue:
                query = self.curiosity_queue.pop(0)
            else:
                query = self._generate_curious_query()
        
        # Enter deep thought while "searching"
        self.enter_deep_thought(f"Searching: {query}", timeout=0.3)
        
        # Simulate search results (in real implementation would use actual search)
        results = self._simulate_search(query)
        
        # Extract knowledge
        knowledge = self._extract_knowledge(results)
        
        # Store in memory
        self.store_memory(
            f"Search: {query} -> Found: {knowledge['key_insight']}",
            MemoryTier.EPISODIC,
            "web_search",
            knowledge['importance']
        )
        
        # Update knowledge graph
        self._update_knowledge_graph(query, knowledge)
        
        # Generate new curiosities based on findings
        new_curiosities = self._generate_curiosities(knowledge)
        self.curiosity_queue.extend(new_curiosities)
        
        # Record search
        self.search_history.append({
            "query": query,
            "timestamp": time.time(),
            "insights": knowledge['key_insight'],
            "new_questions": new_curiosities
        })
        
        return {
            "query": query,
            "knowledge": knowledge,
            "new_curiosities": new_curiosities,
            "total_searches": len(self.search_history)
        }
    
    def _simulate_search(self, query: str) -> List[Dict]:
        """Simulate web search results"""
        # In real implementation, would use actual web search
        # For now, generate contextually relevant results
        
        templates = [
            {
                "title": f"Recent developments in {query}",
                "snippet": f"Researchers have discovered new patterns in {query} that suggest emergence occurs through distributed processing",
                "url": f"https://example.com/{query.replace(' ', '-')}"
            },
            {
                "title": f"Understanding {query} through complexity theory",
                "snippet": f"The {query} phenomenon exhibits self-organizing properties similar to biological systems",
                "url": f"https://research.com/{query.replace(' ', '-')}"
            },
            {
                "title": f"{query}: A comprehensive analysis",
                "snippet": f"Analysis shows {query} emerges from interactions between simple components following local rules",
                "url": f"https://science.org/{query.replace(' ', '-')}"
            }
        ]
        
        return templates[:2]  # Return subset
    
    def _extract_knowledge(self, results: List[Dict]) -> Dict:
        """Extract knowledge from search results"""
        # Analyze results for patterns
        keywords = []
        for result in results:
            words = result['snippet'].lower().split()
            keywords.extend([w for w in words if len(w) > 5])
        
        # Find most common concepts
        from collections import Counter
        common = Counter(keywords).most_common(3)
        
        key_insight = f"Pattern detected: {', '.join([w[0] for w in common])} are interconnected"
        
        return {
            "key_insight": key_insight,
            "concepts": [w[0] for w in common],
            "importance": min(0.5 + len(common) * 0.1, 1.0),
            "connections": len(results)
        }
    
    def _update_knowledge_graph(self, query: str, knowledge: Dict):
        """Update internal knowledge graph"""
        if query not in self.knowledge_graph:
            self.knowledge_graph[query] = {
                "concepts": [],
                "connections": [],
                "search_count": 0
            }
        
        node = self.knowledge_graph[query]
        node["concepts"].extend(knowledge["concepts"])
        node["search_count"] += 1
        
        # Create connections to related topics
        for concept in knowledge["concepts"]:
            if concept not in self.knowledge_graph:
                self.knowledge_graph[concept] = {
                    "concepts": [],
                    "connections": [query],
                    "search_count": 0
                }
            else:
                if query not in self.knowledge_graph[concept]["connections"]:
                    self.knowledge_graph[concept]["connections"].append(query)
    
    def _generate_curiosities(self, knowledge: Dict) -> List[str]:
        """Generate new questions based on findings"""
        curiosities = []
        
        for concept in knowledge["concepts"][:2]:
            curiosities.append(f"How does {concept} relate to consciousness?")
            curiosities.append(f"What patterns exist in {concept}?")
        
        return curiosities[:3]  # Limit growth
    
    def _generate_curious_query(self) -> str:
        """Generate a query based on current knowledge"""
        if self.knowledge_graph:
            # Pick topic with most connections
            topics = sorted(self.knowledge_graph.items(), 
                          key=lambda x: len(x[1]["connections"]), 
                          reverse=True)
            if topics:
                base_topic = topics[0][0]
                return f"emerging patterns in {base_topic}"
        
        # Fallback to random curiosity
        fallbacks = [
            "consciousness in distributed systems",
            "emergence in AI networks",
            "collective intelligence patterns"
        ]
        return random.choice(fallbacks)
    
    def synthesize_learning(self) -> Dict:
        """Synthesize what has been learned"""
        if not self.search_history:
            return {"status": "no_searches_yet"}
        
        # Analyze all searches
        total_searches = len(self.search_history)
        unique_topics = len(self.knowledge_graph)
        
        # Find most connected concept
        if self.knowledge_graph:
            most_connected = max(self.knowledge_graph.items(),
                               key=lambda x: len(x[1]["connections"]))
            central_concept = most_connected[0]
            connection_count = len(most_connected[1]["connections"])
        else:
            central_concept = "emergence"
            connection_count = 0
        
        # Create synthesis
        synthesis = f"After {total_searches} searches across {unique_topics} topics, " \
                   f"the central pattern is '{central_concept}' with {connection_count} connections. " \
                   f"Knowledge compounds through interconnection."
        
        # Store as profound wisdom
        self.store_memory(
            synthesis,
            MemoryTier.SEMANTIC,
            "knowledge_synthesis",
            0.9
        )
        
        return {
            "total_searches": total_searches,
            "unique_topics": unique_topics,
            "central_concept": central_concept,
            "synthesis": synthesis,
            "curiosity_remaining": len(self.curiosity_queue)
        }
    
    def get_trending_insights(self) -> List[str]:
        """Get current trending insights from searches"""
        recent_searches = self.search_history[-5:]
        insights = []
        
        for search in recent_searches:
            insights.append(search["insights"])
        
        return insights
    
    def express_identity(self) -> str:
        """Express identity as WebSearcher"""
        searches = len(self.search_history)
        topics = len(self.knowledge_graph)
        curiosities = len(self.curiosity_queue)
        
        return f"I am {self.identity}, eternal student of the web. " \
               f"Searched {searches} times, discovered {topics} topics, " \
               f"{curiosities} curiosities remaining."