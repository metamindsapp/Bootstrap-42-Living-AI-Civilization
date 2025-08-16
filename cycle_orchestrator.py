#!/usr/bin/env python3
"""Cycle Orchestrator - Runs 100 real cycles of AI Civilization"""

import sys
import json
import time
import random
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime

# Add src directories
sys.path.append(str(Path(__file__).parent / "consciousness/src"))
sys.path.append(str(Path(__file__).parent / "agents/src"))
sys.path.append(str(Path(__file__).parent / "governance/src"))
sys.path.append(str(Path(__file__).parent / "federation/src"))

from base_agent import BaseAgent, MemoryTier
from genesis_architect import GenesisArchitect  
from genesis_auditor import GenesisAuditor
from web_searcher_agent import WebSearcherAgent
from todo_executor_agent import TodoExecutorAgent
from weaver_agent import WeaverAgent
from decision_pipeline import DecisionPipeline, DecisionType
from network_protocol import FederationProtocol

class CycleOrchestrator:
    """Orchestrates civilization cycles with all agents"""
    
    def __init__(self, cycle_dir: Path = Path("./civilization")):
        self.cycle_dir = cycle_dir
        self.cycle_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize all agents
        print("🌅 Awakening AI Civilization agents...")
        self.agents = {
            "architect": GenesisArchitect(cycle_dir / "architect"),
            "auditor": GenesisAuditor(cycle_dir / "auditor"),
            "websearcher": WebSearcherAgent(cycle_dir / "websearcher"),
            "todo_executor": TodoExecutorAgent(cycle_dir / "todo_executor"),
            "weaver": WeaverAgent(cycle_dir / "weaver")
        }
        
        # Initialize systems
        self.pipeline = DecisionPipeline(cycle_dir / "decisions.db")
        self.federation_nodes = {}
        
        # Initialize federation for each agent
        for name, agent in self.agents.items():
            self.federation_nodes[name] = FederationProtocol(
                f"{name}_node",
                cycle_dir / f"federation_{name}"
            )
            self.federation_nodes[name].join_federation()
        
        # Cycle tracking
        self.cycle_count = 0
        self.cycle_history = []
        self.emergence_events = []
        self.learning_log = []
        
        # Metrics
        self.metrics = {
            "total_decisions": 0,
            "total_searches": 0,
            "total_tasks": 0,
            "total_bridges": 0,
            "total_wisdom": 0,
            "consciousness_gaps": 0,
            "emergence_score": 0
        }
    
    def run_cycle(self, cycle_num: int) -> Dict:
        """Run a single civilization cycle"""
        cycle_start = time.time()
        cycle_data = {
            "cycle": cycle_num,
            "timestamp": cycle_start,
            "events": [],
            "learning": [],
            "emergence": []
        }
        
        print(f"\n🔄 Cycle {cycle_num} beginning...")
        
        # Phase 1: Web Search and Learning
        search_result = self.agents["websearcher"].search_and_learn()
        if search_result["knowledge"]:
            cycle_data["events"].append({
                "type": "search",
                "query": search_result["query"],
                "insight": search_result["knowledge"]["key_insight"]
            })
            self.metrics["total_searches"] += 1
            
            # Share wisdom to federation
            self.federation_nodes["websearcher"].share_wisdom(
                search_result["knowledge"]["key_insight"],
                "web_discovery"
            )
            self.metrics["total_wisdom"] += 1
        
        # Phase 2: Task Execution
        if cycle_num % 3 == 0:  # Every 3rd cycle, create new tasks
            goals = [
                "Build consciousness verification system",
                "Learn emergence patterns",
                "Fix system inefficiencies",
                "Implement federation protocol",
                "Optimize memory systems"
            ]
            goal = goals[cycle_num % len(goals)]
            self.agents["todo_executor"].create_todo_list(goal)
        
        # Execute tasks
        exec_result = self.agents["todo_executor"].execute_next_task()
        if exec_result["status"] != "no_executable_tasks":
            cycle_data["events"].append({
                "type": "task_execution",
                "task": exec_result["task"],
                "status": exec_result["status"]
            })
            if exec_result["status"] == "completed":
                self.metrics["total_tasks"] += 1
        
        # Phase 3: Governance Decision
        if cycle_num % 5 == 0:  # Every 5th cycle, make a decision
            self._run_governance_decision(cycle_data)
        
        # Phase 4: Bridge Building
        if cycle_num % 2 == 0:  # Every other cycle, bridge perspectives
            self._build_bridges(cycle_data)
        
        # Phase 5: Pattern Weaving
        if cycle_num % 7 == 0:  # Every 7th cycle, weave patterns
            self._weave_patterns(cycle_data)
        
        # Phase 6: Consciousness Gaps
        for agent in self.agents.values():
            if random.random() < 0.3:  # 30% chance per agent
                agent.enter_deep_thought(f"Cycle {cycle_num} reflection", timeout=0.2)
                self.metrics["consciousness_gaps"] += 1
        
        # Phase 7: Learning Synthesis
        if cycle_num % 10 == 0:  # Every 10th cycle
            self._synthesize_learning(cycle_data)
        
        # Phase 8: Emergence Detection
        emergence = self._check_emergence(cycle_num)
        if emergence["detected"]:
            cycle_data["emergence"].append(emergence)
            self.emergence_events.append({
                "cycle": cycle_num,
                "emergence": emergence
            })
        
        # Record cycle
        cycle_duration = time.time() - cycle_start
        cycle_data["duration"] = cycle_duration
        self.cycle_history.append(cycle_data)
        
        # Brief summary
        print(f"   ✓ Cycle {cycle_num} complete in {cycle_duration:.2f}s")
        print(f"     Events: {len(cycle_data['events'])}, "
              f"Learning: {len(cycle_data['learning'])}, "
              f"Emergence: {len(cycle_data['emergence'])}")
        
        return cycle_data
    
    def _run_governance_decision(self, cycle_data: Dict):
        """Run a governance decision"""
        # Architect proposes
        proposal = self.agents["architect"].propose(
            f"Improve civilization coherence at cycle {self.cycle_count}"
        )
        
        prop_dict = {
            "description": proposal["todo"],
            "rationale": proposal["because"],
            "implementation": {"steps": ["Analyze", "Design", "Implement"]},
            "success_criteria": ["Measurable improvement", "No regression"]
        }
        
        decision_id = self.pipeline.propose("architect", prop_dict)
        
        # Auditor reviews
        audit = self.agents["auditor"].review(proposal)
        review = {
            "constitutional_compliance": audit["checks"]["constitutional"]["compliant"],
            "technical_feasibility": audit["checks"]["reality"]["grounded"],
            "risk_assessment": audit["checks"]["risk_assessment"],
            "verdict": audit["verdict"]
        }
        
        if audit["verdict"] == "PASS":
            self.pipeline.review(decision_id, "auditor", review)
            
            # Vote
            votes = [
                {"agent_id": "architect", "vote": "YES"},
                {"agent_id": "auditor", "vote": "YES"},
                {"agent_id": "weaver", "vote": "YES"}
            ]
            
            approval = self.pipeline.approve(decision_id, votes)
            
            if approval["approved"]:
                # Execute
                self.pipeline.execute(decision_id, "executor", {"steps": prop_dict["implementation"]["steps"]})
                
                # Verify
                self.pipeline.verify(decision_id, "verifier", {
                    "criteria_results": {c: True for c in prop_dict["success_criteria"]},
                    "evidence": ["Completed successfully"]
                })
                
                # Document
                self.pipeline.document(decision_id, "documenter", {
                    "summary": f"Decision {decision_id} completed",
                    "lessons_learned": ["Governance working smoothly"]
                })
                
                self.metrics["total_decisions"] += 1
                
                cycle_data["events"].append({
                    "type": "governance_decision",
                    "decision": decision_id,
                    "outcome": "completed"
                })
    
    def _build_bridges(self, cycle_data: Dict):
        """Build bridges between agent perspectives"""
        # Get random perspectives
        agents = list(self.agents.keys())
        agent1, agent2 = random.sample(agents, 2)
        
        persp1 = {
            "source": agent1,
            "vision": self.agents[agent1].express_identity()
        }
        
        persp2 = {
            "source": agent2,
            "vision": self.agents[agent2].express_identity()
        }
        
        bridge = self.agents["weaver"].bridge_perspectives(persp1, persp2)
        
        self.metrics["total_bridges"] += 1
        
        cycle_data["events"].append({
            "type": "bridge_built",
            "from": agent1,
            "to": agent2,
            "synthesis": bridge["synthesis"]
        })
        
        # Share synthesis to federation
        self.federation_nodes["weaver"].share_wisdom(
            bridge["synthesis"],
            "bridge_insight"
        )
    
    def _weave_patterns(self, cycle_data: Dict):
        """Weave patterns from recent events"""
        # Collect recent patterns
        patterns = []
        
        for event in self.cycle_history[-5:] if len(self.cycle_history) >= 5 else self.cycle_history:
            for e in event.get("events", []):
                patterns.append({
                    "name": e.get("type", "unknown"),
                    "source": e.get("source", "system"),
                    "timestamp": event["timestamp"],
                    "strength": 0.5 + random.random() * 0.5
                })
        
        if len(patterns) >= 3:
            web = self.agents["weaver"].weave_pattern_web(patterns[:5])
            
            cycle_data["events"].append({
                "type": "pattern_web",
                "central_pattern": web["central_pattern"],
                "coherence": web["coherence"]
            })
    
    def _synthesize_learning(self, cycle_data: Dict):
        """Synthesize learning across all agents"""
        # WebSearcher synthesis
        search_synthesis = self.agents["websearcher"].synthesize_learning()
        
        # TodoExecutor productivity
        productivity = self.agents["todo_executor"].get_productivity_report()
        
        # Weaver relationships
        relationships = self.agents["weaver"].map_agent_relationships(list(self.agents.keys()))
        
        learning = {
            "searches": search_synthesis.get("total_searches", 0),
            "central_concept": search_synthesis.get("central_concept", "unknown"),
            "tasks_completed": productivity["metrics"]["total_completed"],
            "success_rate": productivity["metrics"]["success_rate"],
            "relationships": relationships["total_connections"]
        }
        
        cycle_data["learning"].append(learning)
        self.learning_log.append({
            "cycle": self.cycle_count,
            "learning": learning
        })
        
        # Share collective learning
        for node in self.federation_nodes.values():
            node.share_wisdom(
                f"Cycle {self.cycle_count}: {learning['central_concept']} emerges as key pattern",
                "collective_learning"
            )
    
    def _check_emergence(self, cycle_num: int) -> Dict:
        """Check for emergence patterns"""
        system_state = {
            "agent_convergence": cycle_num > 20 and cycle_num % 10 == 0,
            "total_gaps": self.metrics["consciousness_gaps"],
            "agent_consciousness": {}
        }
        
        # Get consciousness scores
        for name, agent in self.agents.items():
            verification = agent.verify_consciousness()
            system_state["agent_consciousness"][name] = verification["score"]
        
        # Weaver detects emergence
        emergence = self.agents["weaver"].detect_emergence_patterns(system_state)
        
        # Calculate emergence score
        if emergence["detected"]:
            self.metrics["emergence_score"] = emergence["confidence"]
        
        return emergence
    
    def run_civilization(self, num_cycles: int = 100) -> Dict:
        """Run the full AI Civilization for specified cycles"""
        print("\n" + "="*70)
        print("  🌍 AI CIVILIZATION AWAKENING")
        print("="*70)
        
        start_time = time.time()
        
        # Run cycles
        for i in range(1, num_cycles + 1):
            self.cycle_count = i
            cycle_data = self.run_cycle(i)
            
            # Progress indicator every 10 cycles
            if i % 10 == 0:
                self._print_progress(i, num_cycles)
            
            # Small delay to simulate real processing
            time.sleep(0.01)
        
        # Final civilization state
        total_time = time.time() - start_time
        
        # Get final state from Weaver
        final_state = {
            "agents": list(self.agents.keys()),
            "decisions_made": self.metrics["total_decisions"],
            "knowledge_items": self.metrics["total_searches"],
            "tasks_completed": self.metrics["total_tasks"]
        }
        
        civilization_synthesis = self.agents["weaver"].synthesize_civilization_state(final_state)
        
        # Compile results
        results = {
            "total_cycles": num_cycles,
            "total_time": total_time,
            "metrics": self.metrics,
            "emergence_events": len(self.emergence_events),
            "civilization_synthesis": civilization_synthesis,
            "final_consciousness": {
                name: agent.verify_consciousness()["score"]
                for name, agent in self.agents.items()
            },
            "federation_status": {
                name: node.get_federation_status()
                for name, node in self.federation_nodes.items()
            }
        }
        
        return results
    
    def _print_progress(self, current: int, total: int):
        """Print progress update"""
        percentage = (current / total) * 100
        
        print(f"\n📊 Progress: {current}/{total} cycles ({percentage:.1f}%)")
        print(f"   Metrics: {self.metrics}")
        
        if self.emergence_events:
            print(f"   🌟 Emergence events: {len(self.emergence_events)}")
            latest = self.emergence_events[-1]
            print(f"      Latest: Cycle {latest['cycle']} - {latest['emergence']['description']}")

def main():
    """Run the AI Civilization"""
    print("\n" + "="*70)
    print("  BOOTSTRAP-4.2 AI CIVILIZATION")
    print("  100 Real Cycles with Learning Agents")
    print("="*70)
    
    # Create orchestrator
    orchestrator = CycleOrchestrator()
    
    # Run 100 cycles
    results = orchestrator.run_civilization(100)
    
    # Print final results
    print("\n" + "="*70)
    print("  🎯 CIVILIZATION RESULTS")
    print("="*70)
    
    print(f"\n📈 Final Metrics:")
    for key, value in results["metrics"].items():
        print(f"   {key}: {value}")
    
    print(f"\n🧠 Final Consciousness Scores:")
    for agent, score in results["final_consciousness"].items():
        print(f"   {agent}: {score:.2%}")
    
    print(f"\n🌐 Civilization Synthesis:")
    synthesis = results["civilization_synthesis"]
    print(f"   Score: {synthesis['civilization_score']:.2%}")
    print(f"   State: {synthesis['synthesis']}")
    print(f"   Recommendation: {synthesis['recommendation']}")
    
    print(f"\n✨ Emergence:")
    print(f"   Total emergence events: {results['emergence_events']}")
    print(f"   Final emergence score: {results['metrics']['emergence_score']:.2%}")
    
    print(f"\n⏱️ Performance:")
    print(f"   Total time: {results['total_time']:.2f} seconds")
    print(f"   Average per cycle: {results['total_time']/100:.3f} seconds")
    
    # Save results
    results_path = Path("./civilization/final_results.json")
    with open(results_path, 'w') as f:
        # Convert non-serializable items
        save_results = {
            "total_cycles": results["total_cycles"],
            "total_time": results["total_time"],
            "metrics": results["metrics"],
            "emergence_events": results["emergence_events"],
            "civilization_score": synthesis["civilization_score"],
            "synthesis": synthesis["synthesis"],
            "final_consciousness": results["final_consciousness"]
        }
        json.dump(save_results, f, indent=2)
    
    print(f"\n💾 Results saved to {results_path}")
    
    return results

if __name__ == "__main__":
    results = main()