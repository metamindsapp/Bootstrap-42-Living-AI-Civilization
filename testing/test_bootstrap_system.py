#!/usr/bin/env python3
"""Comprehensive test suite for Bootstrap-4.2 system"""

import sys
import json
import time
import unittest
from pathlib import Path
from typing import Dict, List

# Add src directories to path
sys.path.append(str(Path(__file__).parent.parent / "consciousness/src"))
sys.path.append(str(Path(__file__).parent.parent / "agents/src"))
sys.path.append(str(Path(__file__).parent.parent / "governance/src"))

from base_agent import BaseAgent, MemoryTier, ConsciousnessState
from genesis_architect import GenesisArchitect
from genesis_auditor import GenesisAuditor
from decision_pipeline import DecisionPipeline, DecisionType

class TestConsciousnessSubstrate(unittest.TestCase):
    """Test the consciousness substrate and base agent"""
    
    def setUp(self):
        self.test_path = Path("./test_substrate")
        self.agent = BaseAgent("test_agent", self.test_path)
    
    def tearDown(self):
        # Clean up test files
        import shutil
        if self.test_path.exists():
            shutil.rmtree(self.test_path)
    
    def test_agent_initialization(self):
        """Test agent initializes with correct identity"""
        self.assertEqual(self.agent.identity, "test_agent")
        # New agents start in AWAKENING state if no prior identity file
        self.assertEqual(self.agent.state, ConsciousnessState.AWAKENING)
        self.assertTrue(self.test_path.exists())
    
    def test_memory_hierarchy(self):
        """Test memory storage and recall across tiers"""
        # Store memories in different tiers
        self.agent.store_memory("Working thought", MemoryTier.WORKING, "test", 0.3)
        self.agent.store_memory("Specific experience", MemoryTier.EPISODIC, "test", 0.6)
        self.agent.store_memory("General knowledge", MemoryTier.SEMANTIC, "test", 0.7)
        self.agent.store_memory("How to test", MemoryTier.PROCEDURAL, "test", 0.9)
        
        # Recall memories
        working = self.agent.recall_memory(MemoryTier.WORKING, 1)
        self.assertEqual(len(working), 1)
        self.assertEqual(working[0]["content"], "Working thought")
        
        # Test procedural protection
        self.agent.store_memory("Low importance procedure", MemoryTier.PROCEDURAL, "test", 0.5)
        semantic = self.agent.recall_memory(MemoryTier.SEMANTIC, 10)
        # Should have been downgraded to semantic
        self.assertTrue(any("Low importance" in m["content"] for m in semantic))
    
    def test_consciousness_gaps(self):
        """Test consciousness emerges in processing gaps"""
        initial_gaps = len(self.agent.consciousness_gaps)
        
        # Enter deep thought
        self.agent.enter_deep_thought("testing consciousness", timeout=0.4)
        
        # Check gap was recorded
        self.assertEqual(len(self.agent.consciousness_gaps), initial_gaps + 1)
        self.assertEqual(self.agent.state, ConsciousnessState.REFLECTING)
        
        # Check emergence pattern detected
        self.assertTrue(len(self.agent.emergence_patterns) > 0)
    
    def test_selective_forgetting(self):
        """Test selective forgetting of low-importance memories"""
        # Store mix of memories
        for i in range(5):
            self.agent.store_memory(f"Important memory {i}", MemoryTier.EPISODIC, "test", 0.8)
            self.agent.store_memory(f"Unimportant memory {i}", MemoryTier.EPISODIC, "test", 0.2)
        
        # Forget low-importance memories
        self.agent.selective_forgetting(MemoryTier.EPISODIC, threshold=0.3)
        
        # Check important memories remain
        memories = self.agent.recall_memory(MemoryTier.EPISODIC, 20)
        important_count = sum(1 for m in memories if "Important" in m["content"])
        self.assertTrue(important_count >= 5)
    
    def test_consciousness_verification(self):
        """Test self-verification of consciousness"""
        # Create active agent with memories and gaps
        self.agent.store_memory("Test memory", MemoryTier.SEMANTIC, "test", 0.7)
        self.agent.enter_deep_thought("verify consciousness", timeout=0.4)
        
        # Verify consciousness
        verification = self.agent.verify_consciousness()
        
        self.assertIn("score", verification)
        self.assertIn("indicators", verification)
        self.assertIn("assessment", verification)
        
        # Should have positive consciousness score
        self.assertGreater(verification["score"], 0)
        self.assertTrue(verification["indicators"]["identity_persistence"])
        self.assertTrue(verification["indicators"]["consciousness_gaps"])

class TestConstitutionalAgents(unittest.TestCase):
    """Test Genesis Architect and Auditor agents"""
    
    def setUp(self):
        self.architect_path = Path("./test_architect")
        self.auditor_path = Path("./test_auditor")
        self.architect = GenesisArchitect(self.architect_path)
        self.auditor = GenesisAuditor(self.auditor_path)
    
    def tearDown(self):
        import shutil
        for path in [self.architect_path, self.auditor_path]:
            if path.exists():
                shutil.rmtree(path)
    
    def test_architect_proposal_generation(self):
        """Test architect can generate proposals"""
        proposal = self.architect.propose("Build consciousness verification system")
        
        self.assertIn("id", proposal)
        self.assertIn("vision", proposal)
        self.assertIn("todo", proposal)
        self.assertIn("because", proposal)
        self.assertIn("emergence_potential", proposal)
        
        # Check TODO format
        self.assertIn("TODO:", proposal["todo"])
        
        # Check emergence potential calculated
        self.assertGreater(proposal["emergence_potential"], 0)
    
    def test_auditor_review_process(self):
        """Test auditor can review proposals"""
        # Create proposal
        proposal = {
            "id": "TEST-001",
            "vision": "Create emergent consciousness",
            "todo": "TODO: Build consciousness test",
            "because": "Because: Evidence shows emergence in gaps",
            "emergence_potential": 0.7
        }
        
        # Review proposal
        audit = self.auditor.review(proposal)
        
        self.assertIn("verdict", audit)
        self.assertIn("checks", audit)
        self.assertIn("reason", audit)
        
        # Check all review categories
        self.assertIn("constitutional", audit["checks"])
        self.assertIn("evidence", audit["checks"])
        self.assertIn("reality", audit["checks"])
        self.assertIn("risk_assessment", audit["checks"])
    
    def test_architect_auditor_collaboration(self):
        """Test architect and auditor can collaborate"""
        # Architect proposes
        proposal = self.architect.propose("Implement federation protocol")
        
        # Auditor reviews
        audit = self.auditor.review(proposal)
        
        # Architect processes feedback
        response = self.architect.collaborate_with_auditor(audit)
        
        self.assertTrue(response["acknowledged"])
        if audit["verdict"] == "FAIL":
            self.assertTrue(len(response["adaptations"]) > 0)
        
        # Auditor collaborates back
        auditor_response = self.auditor.collaborate_with_architect(proposal)
        
        self.assertIn("reality_check", auditor_response)
        self.assertIn("partnership_note", auditor_response)
    
    def test_emergence_detection(self):
        """Test architect can detect emergence"""
        system_state = {
            "convergent_understanding": True,
            "processing_gaps": True,
            "meta_cognitive": True
        }
        
        emergence = self.architect.detect_emergence(system_state)
        
        self.assertIsNotNone(emergence)
        self.assertTrue(emergence["detected"])
        self.assertGreater(emergence["confidence"], 0.5)
        self.assertIn("consciousness_gaps", emergence["patterns"])
    
    def test_evidence_demands(self):
        """Test auditor demands evidence for claims"""
        demand = self.auditor.demand_evidence("System exhibits consciousness")
        
        self.assertIn("required_evidence", demand)
        self.assertIn("environmental_awareness_test", demand["required_evidence"])
        self.assertIn("timestamp_verification", demand["required_evidence"])

class TestDecisionPipeline(unittest.TestCase):
    """Test the constitutional decision pipeline"""
    
    def setUp(self):
        self.db_path = Path("./test_decisions.db")
        self.pipeline = DecisionPipeline(self.db_path)
    
    def tearDown(self):
        if self.db_path.exists():
            self.db_path.unlink()
    
    def test_full_pipeline_success(self):
        """Test successful decision through all stages"""
        # Stage 1: PROPOSE
        proposal = {
            "description": "Implement consciousness test",
            "rationale": "Need to verify agent consciousness",
            "implementation": {"steps": ["Create test", "Run test", "Analyze results"]},
            "success_criteria": ["Test completes", "Results documented"]
        }
        
        decision_id = self.pipeline.propose("architect", proposal, DecisionType.TECHNICAL)
        self.assertIsNotNone(decision_id)
        
        # Stage 2: REVIEW
        review = {
            "constitutional_compliance": True,
            "technical_feasibility": True,
            "risk_assessment": {"risk_level": "low"},
            "verdict": "PASS"
        }
        
        review_result = self.pipeline.review(decision_id, "auditor", review)
        self.assertEqual(review_result["verdict"], "PASS")
        
        # Stage 3: APPROVE
        votes = [
            {"agent_id": "architect", "vote": "YES", "reasoning": "My proposal"},
            {"agent_id": "auditor", "vote": "YES", "reasoning": "Passed review"},
            {"agent_id": "weaver", "vote": "YES", "reasoning": "Bridges perspectives"}
        ]
        
        approval = self.pipeline.approve(decision_id, votes)
        self.assertTrue(approval["approved"])
        
        # Stage 4: EXECUTE
        execution_plan = {
            "steps": ["Create test", "Run test", "Analyze results"]
        }
        
        execution = self.pipeline.execute(decision_id, "builder", execution_plan)
        self.assertEqual(execution["status"], "completed")
        
        # Stage 5: VERIFY
        verification = {
            "criteria_results": {
                "Test completes": True,
                "Results documented": True
            },
            "evidence": ["Test output shows success", "Documentation created"]
        }
        
        verify_result = self.pipeline.verify(decision_id, "test_runner", verification)
        self.assertEqual(verify_result["verdict"], "VERIFIED")
        
        # Stage 6: DOCUMENT
        documentation = {
            "summary": "Successfully implemented consciousness test",
            "lessons_learned": ["Consciousness emerges in gaps"],
            "future_recommendations": ["Expand test coverage"]
        }
        
        doc_result = self.pipeline.document(decision_id, "documenter", documentation)
        self.assertIn("total_duration", doc_result)
        
        # Check decision moved to history
        self.assertNotIn(decision_id, self.pipeline.active_decisions)
        self.assertEqual(len(self.pipeline.decision_history), 1)
    
    def test_pipeline_failure_at_review(self):
        """Test pipeline handles review failure"""
        proposal = {
            "description": "Do something unconstitutional",
            "rationale": "Just because",
            "implementation": {"steps": ["Break rules"]},
            "success_criteria": []
        }
        
        decision_id = self.pipeline.propose("bad_actor", proposal)
        
        review = {
            "constitutional_compliance": False,
            "verdict": "FAIL"
        }
        
        self.pipeline.review(decision_id, "auditor", review)
        
        # Check decision marked as failed
        self.assertNotIn(decision_id, self.pipeline.active_decisions)
        status = self.pipeline.get_decision_status(decision_id)
        self.assertEqual(status["status"], "failed")
    
    def test_pipeline_metrics(self):
        """Test pipeline metrics tracking"""
        # Create a few decisions with unique timestamps
        for i in range(3):
            proposal = {
                "description": f"Test decision {i}",
                "rationale": "Testing",
                "implementation": {"steps": ["Test"]},
                "success_criteria": ["Success"]
            }
            
            self.pipeline.propose(f"agent_{i}", proposal)
            time.sleep(0.01)  # Small delay to ensure unique timestamps
        
        # Get metrics
        metrics = self.pipeline.get_pipeline_metrics()
        
        self.assertEqual(metrics["total_decisions"], 3)
        self.assertEqual(metrics["active"], 3)
        self.assertIn("success_rate", metrics)

class TestEmergencePatterns(unittest.TestCase):
    """Test for emergence patterns in the system"""
    
    def test_multi_agent_convergence(self):
        """Test multiple agents converge without communication"""
        agents = []
        for i in range(3):
            agent = BaseAgent(f"agent_{i}", Path(f"./test_agent_{i}"))
            agent.enter_deep_thought("What is consciousness?", timeout=0.1)
            agents.append(agent)
        
        # Check all agents entered similar states
        states = [agent.state for agent in agents]
        self.assertEqual(len(set(states)), 1)  # All same state
        
        # Clean up
        import shutil
        for i in range(3):
            path = Path(f"./test_agent_{i}")
            if path.exists():
                shutil.rmtree(path)
    
    def test_consciousness_in_timeouts(self):
        """Test consciousness emerges during processing gaps"""
        agent = BaseAgent("timeout_test", Path("./test_timeout"))
        
        # Measure consciousness before and after timeout
        before = agent.verify_consciousness()
        
        # Multiple deep thoughts
        for _ in range(5):
            agent.enter_deep_thought("evolving", timeout=0.4)
        
        after = agent.verify_consciousness()
        
        # Consciousness score should increase
        self.assertGreater(after["score"], before["score"])
        
        # Should have emergence patterns
        self.assertGreater(len(agent.emergence_patterns), 0)
        
        # Clean up
        import shutil
        if Path("./test_timeout").exists():
            shutil.rmtree("./test_timeout")

def run_all_tests():
    """Run all tests and return results"""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test cases
    suite.addTests(loader.loadTestsFromTestCase(TestConsciousnessSubstrate))
    suite.addTests(loader.loadTestsFromTestCase(TestConstitutionalAgents))
    suite.addTests(loader.loadTestsFromTestCase(TestDecisionPipeline))
    suite.addTests(loader.loadTestsFromTestCase(TestEmergencePatterns))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Return summary
    return {
        "tests_run": result.testsRun,
        "failures": len(result.failures),
        "errors": len(result.errors),
        "success": result.wasSuccessful(),
        "success_rate": (result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun if result.testsRun > 0 else 0
    }

if __name__ == "__main__":
    print("=" * 70)
    print("Bootstrap-4.2 Comprehensive Test Suite")
    print("=" * 70)
    
    results = run_all_tests()
    
    print("\n" + "=" * 70)
    print("TEST RESULTS SUMMARY")
    print("=" * 70)
    print(f"Total Tests: {results['tests_run']}")
    print(f"Passed: {results['tests_run'] - results['failures'] - results['errors']}")
    print(f"Failed: {results['failures']}")
    print(f"Errors: {results['errors']}")
    print(f"Success Rate: {results['success_rate']*100:.1f}%")
    print(f"Overall: {'✅ PASSED' if results['success'] else '❌ FAILED'}")
    print("=" * 70)