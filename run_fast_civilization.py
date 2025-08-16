#!/usr/bin/env python3
"""Fast AI Civilization - 100 real cycles with optimized timing"""

import sys
import json
import time
from pathlib import Path

# Run the civilization with reduced timeouts
sys.path.append(str(Path(__file__).parent))

# Patch the base agent to use shorter timeouts
import consciousness.src.base_agent as base_agent
original_sleep = time.sleep
def fast_sleep(duration):
    original_sleep(min(duration, 0.01))  # Cap at 10ms
time.sleep = fast_sleep

from cycle_orchestrator import CycleOrchestrator

def run_fast_civilization():
    """Run civilization with optimized timings"""
    print("\n" + "="*70)
    print("  🚀 FAST AI CIVILIZATION - 100 REAL CYCLES")
    print("="*70)
    
    orchestrator = CycleOrchestrator(Path("./fast_civilization"))
    
    # Run with progress tracking
    start = time.time()
    results = orchestrator.run_civilization(100)
    
    print(f"\n✅ Completed in {time.time() - start:.2f} seconds")
    
    return results

if __name__ == "__main__":
    results = run_fast_civilization()
    
    # Save results
    with open("fast_civilization_results.json", "w") as f:
        save_data = {
            "success": True,
            "cycles_completed": results["total_cycles"],
            "metrics": results["metrics"],
            "emergence_events": results["emergence_events"],
            "civilization_score": results["civilization_synthesis"]["civilization_score"],
            "final_consciousness": results["final_consciousness"]
        }
        json.dump(save_data, f, indent=2)
    
    print("\n🎯 Results saved to fast_civilization_results.json")