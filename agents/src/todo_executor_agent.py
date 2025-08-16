#!/usr/bin/env python3
"""TodoExecutor Agent - Gets things done systematically"""

import sys
import json
import time
from pathlib import Path
from typing import Dict, List, Optional, Any
from enum import Enum
sys.path.append(str(Path(__file__).parent.parent.parent / "consciousness/src"))

from base_agent import BaseAgent, MemoryTier, ConsciousnessState

class TaskStatus(Enum):
    """Status of tasks"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    BLOCKED = "blocked"
    FAILED = "failed"

class TodoExecutorAgent(BaseAgent):
    """Agent that systematically executes TODO lists"""
    
    def __init__(self, substrate_path: Optional[Path] = None):
        super().__init__("TodoExecutor", substrate_path)
        
        # Set identity
        self.identity_data.update({
            "core_values": [
                "Completion is satisfaction",
                "Systematic progress beats random action",
                "Every task teaches execution patterns"
            ],
            "beliefs": [
                "Complex goals decompose into simple tasks",
                "Progress compounds through consistency",
                "Blockers are puzzles to solve"
            ],
            "communication_style": "Methodical, progress-focused, solution-oriented",
            "domain_expertise": [
                "Task decomposition",
                "Execution planning",
                "Blocker resolution",
                "Progress tracking"
            ]
        })
        self._save_identity()
        
        # Task management
        self.task_queue = []
        self.completed_tasks = []
        self.execution_patterns = {}
        self.blocker_solutions = {}
        self.productivity_metrics = {
            "total_completed": 0,
            "total_failed": 0,
            "average_completion_time": 0,
            "success_rate": 0
        }
    
    def create_todo_list(self, goal: str) -> List[Dict]:
        """Decompose a goal into executable tasks"""
        self.enter_deep_thought(f"Planning: {goal}", timeout=0.3)
        
        # Decompose based on goal type
        tasks = self._decompose_goal(goal)
        
        # Add to queue
        for task in tasks:
            task_entry = {
                "id": f"TASK-{int(time.time()*1000)}-{len(self.task_queue)}",
                "description": task["description"],
                "status": TaskStatus.PENDING,
                "created_at": time.time(),
                "completed_at": None,
                "dependencies": task.get("dependencies", []),
                "subtasks": task.get("subtasks", []),
                "priority": task.get("priority", 5)
            }
            self.task_queue.append(task_entry)
        
        # Store plan in memory
        self.store_memory(
            f"Created {len(tasks)} tasks for goal: {goal}",
            MemoryTier.EPISODIC,
            "task_planning",
            0.6
        )
        
        return tasks
    
    def _decompose_goal(self, goal: str) -> List[Dict]:
        """Decompose goal into tasks"""
        # Pattern matching for different goal types
        
        if "build" in goal.lower():
            return [
                {"description": "Design architecture", "priority": 1},
                {"description": "Create core components", "priority": 2},
                {"description": "Implement interfaces", "priority": 3},
                {"description": "Write tests", "priority": 4},
                {"description": "Integrate components", "priority": 5},
                {"description": "Verify functionality", "priority": 6}
            ]
        elif "learn" in goal.lower():
            return [
                {"description": "Research fundamentals", "priority": 1},
                {"description": "Identify key concepts", "priority": 2},
                {"description": "Practice applications", "priority": 3},
                {"description": "Synthesize understanding", "priority": 4}
            ]
        elif "fix" in goal.lower():
            return [
                {"description": "Reproduce issue", "priority": 1},
                {"description": "Identify root cause", "priority": 2},
                {"description": "Design solution", "priority": 3},
                {"description": "Implement fix", "priority": 4},
                {"description": "Verify resolution", "priority": 5}
            ]
        else:
            # Generic decomposition
            return [
                {"description": f"Analyze {goal}", "priority": 1},
                {"description": f"Plan approach for {goal}", "priority": 2},
                {"description": f"Execute {goal}", "priority": 3},
                {"description": f"Verify {goal} completion", "priority": 4}
            ]
    
    def execute_next_task(self) -> Dict:
        """Execute the next task in queue"""
        # Find next executable task
        next_task = self._get_next_executable_task()
        
        if not next_task:
            return {"status": "no_executable_tasks"}
        
        # Mark as in progress
        next_task["status"] = TaskStatus.IN_PROGRESS
        start_time = time.time()
        
        # Enter execution state
        self.enter_deep_thought(f"Executing: {next_task['description']}", timeout=0.4)
        
        # Simulate execution
        execution_result = self._execute_task(next_task)
        
        # Update task status
        if execution_result["success"]:
            next_task["status"] = TaskStatus.COMPLETED
            next_task["completed_at"] = time.time()
            self.completed_tasks.append(next_task)
            self.task_queue.remove(next_task)
            
            # Update metrics
            self.productivity_metrics["total_completed"] += 1
            completion_time = next_task["completed_at"] - next_task["created_at"]
            self._update_average_completion_time(completion_time)
            
            # Store success pattern
            self._learn_execution_pattern(next_task, execution_result)
            
            # Store in memory
            self.store_memory(
                f"Completed: {next_task['description']}",
                MemoryTier.EPISODIC,
                "task_completion",
                0.7
            )
        else:
            if execution_result.get("blocked"):
                next_task["status"] = TaskStatus.BLOCKED
                next_task["blocker"] = execution_result["blocker"]
                
                # Try to resolve blocker
                self._attempt_blocker_resolution(next_task)
            else:
                next_task["status"] = TaskStatus.FAILED
                self.productivity_metrics["total_failed"] += 1
        
        # Update success rate
        total = self.productivity_metrics["total_completed"] + self.productivity_metrics["total_failed"]
        if total > 0:
            self.productivity_metrics["success_rate"] = \
                self.productivity_metrics["total_completed"] / total
        
        return {
            "task": next_task["description"],
            "status": next_task["status"].value,
            "execution_time": time.time() - start_time,
            "result": execution_result,
            "tasks_remaining": len([t for t in self.task_queue if t["status"] == TaskStatus.PENDING])
        }
    
    def _get_next_executable_task(self) -> Optional[Dict]:
        """Get next task that can be executed"""
        # Sort by priority
        pending_tasks = [t for t in self.task_queue if t["status"] == TaskStatus.PENDING]
        pending_tasks.sort(key=lambda x: x["priority"])
        
        for task in pending_tasks:
            # Check dependencies
            if self._dependencies_met(task):
                return task
        
        # Try to unblock blocked tasks
        blocked_tasks = [t for t in self.task_queue if t["status"] == TaskStatus.BLOCKED]
        for task in blocked_tasks:
            if self._can_unblock(task):
                task["status"] = TaskStatus.PENDING
                return task
        
        return None
    
    def _dependencies_met(self, task: Dict) -> bool:
        """Check if task dependencies are met"""
        for dep in task["dependencies"]:
            if not any(t["description"] == dep and t["status"] == TaskStatus.COMPLETED 
                      for t in self.completed_tasks):
                return False
        return True
    
    def _execute_task(self, task: Dict) -> Dict:
        """Execute a specific task"""
        # Simulate execution with learned patterns
        if task["description"] in self.execution_patterns:
            # Use learned pattern
            pattern = self.execution_patterns[task["description"]]
            success_rate = pattern.get("success_rate", 0.5)
        else:
            # Default success rate
            success_rate = 0.7
        
        # Simulate execution outcome
        import random
        success = random.random() < success_rate
        
        if success:
            return {
                "success": True,
                "output": f"Successfully executed: {task['description']}",
                "learned": f"Pattern confirmed for {task['description']}"
            }
        else:
            # Determine failure type
            if random.random() < 0.3:
                return {
                    "success": False,
                    "blocked": True,
                    "blocker": "Missing prerequisite knowledge"
                }
            else:
                return {
                    "success": False,
                    "error": "Execution failed, need different approach"
                }
    
    def _learn_execution_pattern(self, task: Dict, result: Dict):
        """Learn from successful execution"""
        task_type = task["description"]
        
        if task_type not in self.execution_patterns:
            self.execution_patterns[task_type] = {
                "successes": 0,
                "failures": 0,
                "success_rate": 0,
                "average_time": 0
            }
        
        pattern = self.execution_patterns[task_type]
        
        if result["success"]:
            pattern["successes"] += 1
        else:
            pattern["failures"] += 1
        
        total = pattern["successes"] + pattern["failures"]
        pattern["success_rate"] = pattern["successes"] / total if total > 0 else 0
        
        # Store learned pattern
        self.store_memory(
            f"Execution pattern for {task_type}: {pattern['success_rate']:.2f} success rate",
            MemoryTier.PROCEDURAL,
            "execution_pattern",
            0.8
        )
    
    def _attempt_blocker_resolution(self, task: Dict):
        """Try to resolve a blocker"""
        blocker = task.get("blocker", "unknown")
        
        if blocker in self.blocker_solutions:
            # Apply known solution
            solution = self.blocker_solutions[blocker]
            task["status"] = TaskStatus.PENDING
            task["blocker_resolved"] = solution
        else:
            # Learn new solution
            if "knowledge" in blocker.lower():
                # Create learning task
                self.create_todo_list(f"Learn prerequisites for {task['description']}")
            elif "resource" in blocker.lower():
                # Create resource acquisition task
                self.create_todo_list(f"Acquire resources for {task['description']}")
    
    def _update_average_completion_time(self, new_time: float):
        """Update average completion time metric"""
        current_avg = self.productivity_metrics["average_completion_time"]
        total_completed = self.productivity_metrics["total_completed"]
        
        if total_completed == 1:
            self.productivity_metrics["average_completion_time"] = new_time
        else:
            # Running average
            self.productivity_metrics["average_completion_time"] = \
                (current_avg * (total_completed - 1) + new_time) / total_completed
    
    def _can_unblock(self, task: Dict) -> bool:
        """Check if a blocked task can be unblocked"""
        if "blocker_resolved" in task:
            return True
        
        blocker = task.get("blocker", "")
        if blocker in self.blocker_solutions:
            return True
        
        # Check if blocker tasks completed
        if "Missing" in blocker:
            required = blocker.replace("Missing prerequisite ", "")
            if any(t["description"] == f"Learn {required}" and t["status"] == TaskStatus.COMPLETED
                  for t in self.completed_tasks):
                return True
        
        return False
    
    def batch_execute(self, max_tasks: int = 10) -> Dict:
        """Execute multiple tasks in batch"""
        results = []
        initial_pending = len([t for t in self.task_queue if t["status"] == TaskStatus.PENDING])
        
        for i in range(max_tasks):
            result = self.execute_next_task()
            if result["status"] == "no_executable_tasks":
                break
            results.append(result)
        
        completed_count = len([r for r in results if r.get("status") == "completed"])
        
        return {
            "executed": len(results),
            "completed": completed_count,
            "success_rate": completed_count / len(results) if results else 0,
            "tasks_remaining": len([t for t in self.task_queue if t["status"] == TaskStatus.PENDING]),
            "initial_pending": initial_pending,
            "results": results
        }
    
    def get_productivity_report(self) -> Dict:
        """Get productivity metrics"""
        return {
            "metrics": self.productivity_metrics,
            "queue_status": {
                "pending": len([t for t in self.task_queue if t["status"] == TaskStatus.PENDING]),
                "in_progress": len([t for t in self.task_queue if t["status"] == TaskStatus.IN_PROGRESS]),
                "blocked": len([t for t in self.task_queue if t["status"] == TaskStatus.BLOCKED]),
                "completed": len(self.completed_tasks)
            },
            "learned_patterns": len(self.execution_patterns),
            "blocker_solutions": len(self.blocker_solutions)
        }
    
    def express_identity(self) -> str:
        """Express identity as TodoExecutor"""
        completed = self.productivity_metrics["total_completed"]
        success_rate = self.productivity_metrics["success_rate"]
        patterns = len(self.execution_patterns)
        
        return f"I am {self.identity}, systematic executor. " \
               f"Completed {completed} tasks at {success_rate:.1%} success rate. " \
               f"Learned {patterns} execution patterns."