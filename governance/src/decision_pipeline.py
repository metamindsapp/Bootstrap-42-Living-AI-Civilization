#!/usr/bin/env python3
"""Constitutional Decision Pipeline: PROPOSE→REVIEW→APPROVE→EXECUTE→VERIFY→DOCUMENT"""

import json
import time
import sqlite3
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Any
from enum import Enum

class DecisionStage(Enum):
    """Stages of the constitutional decision process"""
    PROPOSE = "propose"
    REVIEW = "review"
    APPROVE = "approve"
    EXECUTE = "execute"
    VERIFY = "verify"
    DOCUMENT = "document"
    COMPLETE = "complete"
    FAILED = "failed"

class DecisionType(Enum):
    """Types of decisions that can be made"""
    TECHNICAL = "technical"
    GOVERNANCE = "governance"
    EMERGENCY = "emergency"
    EVOLUTIONARY = "evolutionary"
    FEDERATION = "federation"

class DecisionPipeline:
    """Implements the constitutional decision process"""
    
    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or Path("./governance/decisions.db")
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Initialize decision database
        self.conn = sqlite3.connect(str(self.db_path))
        self.conn.execute("pragma journal_mode = WAL")
        self._init_database()
        
        # Track active decisions
        self.active_decisions = {}
        self.decision_history = []
        
    def _init_database(self):
        """Initialize decision tracking database"""
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS decisions (
                id TEXT PRIMARY KEY,
                type TEXT,
                stage TEXT,
                proposer TEXT,
                proposal TEXT,
                review_results TEXT,
                approval_votes TEXT,
                execution_log TEXT,
                verification_results TEXT,
                documentation TEXT,
                created_at REAL,
                updated_at REAL,
                completed_at REAL,
                status TEXT
            )
        """)
        
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS decision_participants (
                decision_id TEXT,
                agent_id TEXT,
                role TEXT,
                vote TEXT,
                reasoning TEXT,
                timestamp REAL,
                FOREIGN KEY (decision_id) REFERENCES decisions (id)
            )
        """)
        
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS decision_metrics (
                decision_id TEXT,
                metric_name TEXT,
                metric_value REAL,
                timestamp REAL,
                FOREIGN KEY (decision_id) REFERENCES decisions (id)
            )
        """)
        
        self.conn.commit()
    
    def propose(self, proposer: str, proposal: Dict, 
                decision_type: DecisionType = DecisionType.TECHNICAL) -> str:
        """Stage 1: PROPOSE - Create a new decision proposal"""
        import random
        decision_id = f"DEC-{int(time.time()*1000)}-{proposer[:4]}-{random.randint(100,999)}"
        
        decision = {
            "id": decision_id,
            "type": decision_type.value,
            "stage": DecisionStage.PROPOSE.value,
            "proposer": proposer,
            "proposal": proposal,
            "created_at": time.time(),
            "updated_at": time.time(),
            "status": "active",
            "pipeline_state": {
                "propose": {"completed": True, "timestamp": time.time()},
                "review": {"completed": False},
                "approve": {"completed": False},
                "execute": {"completed": False},
                "verify": {"completed": False},
                "document": {"completed": False}
            }
        }
        
        # Validate proposal structure
        required_fields = ["description", "rationale", "implementation", "success_criteria"]
        for field in required_fields:
            if field not in proposal:
                raise ValueError(f"Proposal missing required field: {field}")
        
        # Store in database
        self.conn.execute("""
            INSERT INTO decisions 
            (id, type, stage, proposer, proposal, created_at, updated_at, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            decision_id,
            decision_type.value,
            DecisionStage.PROPOSE.value,
            proposer,
            json.dumps(proposal),
            time.time(),
            time.time(),
            "active"
        ))
        
        # Record proposer as participant
        self.conn.execute("""
            INSERT INTO decision_participants
            (decision_id, agent_id, role, timestamp)
            VALUES (?, ?, ?, ?)
        """, (decision_id, proposer, "proposer", time.time()))
        
        self.conn.commit()
        
        # Track active decision
        self.active_decisions[decision_id] = decision
        
        return decision_id
    
    def review(self, decision_id: str, reviewer: str, review: Dict) -> Dict:
        """Stage 2: REVIEW - Review the proposal"""
        if decision_id not in self.active_decisions:
            raise ValueError(f"Decision {decision_id} not found")
        
        decision = self.active_decisions[decision_id]
        
        if decision["stage"] != DecisionStage.PROPOSE.value:
            raise ValueError(f"Decision must be in PROPOSE stage, currently in {decision['stage']}")
        
        # Process review
        review_result = {
            "reviewer": reviewer,
            "timestamp": time.time(),
            "constitutional_compliance": review.get("constitutional_compliance", False),
            "technical_feasibility": review.get("technical_feasibility", False),
            "risk_assessment": review.get("risk_assessment", {}),
            "recommendations": review.get("recommendations", []),
            "verdict": review.get("verdict", "PENDING")
        }
        
        # Update decision
        decision["review_results"] = review_result
        decision["stage"] = DecisionStage.REVIEW.value
        decision["updated_at"] = time.time()
        decision["pipeline_state"]["review"] = {
            "completed": True,
            "timestamp": time.time(),
            "verdict": review_result["verdict"]
        }
        
        # Store in database
        self.conn.execute("""
            UPDATE decisions
            SET stage = ?, review_results = ?, updated_at = ?
            WHERE id = ?
        """, (
            DecisionStage.REVIEW.value,
            json.dumps(review_result),
            time.time(),
            decision_id
        ))
        
        # Record reviewer as participant
        self.conn.execute("""
            INSERT INTO decision_participants
            (decision_id, agent_id, role, vote, reasoning, timestamp)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            decision_id,
            reviewer,
            "reviewer",
            review_result["verdict"],
            json.dumps(review.get("reasoning", {})),
            time.time()
        ))
        
        self.conn.commit()
        
        # Auto-fail if review fails
        if review_result["verdict"] == "FAIL":
            self._fail_decision(decision_id, f"Failed review by {reviewer}")
        
        return review_result
    
    def approve(self, decision_id: str, voters: List[Dict]) -> Dict:
        """Stage 3: APPROVE - Voting on the decision"""
        if decision_id not in self.active_decisions:
            raise ValueError(f"Decision {decision_id} not found")
        
        decision = self.active_decisions[decision_id]
        
        if decision["stage"] != DecisionStage.REVIEW.value:
            raise ValueError(f"Decision must be in REVIEW stage, currently in {decision['stage']}")
        
        # Process votes
        approval_votes = {
            "timestamp": time.time(),
            "votes": voters,
            "total_votes": len(voters),
            "yes_votes": sum(1 for v in voters if v.get("vote") == "YES"),
            "no_votes": sum(1 for v in voters if v.get("vote") == "NO"),
            "abstain_votes": sum(1 for v in voters if v.get("vote") == "ABSTAIN")
        }
        
        # Determine if approved (simple majority for now)
        approval_votes["approved"] = approval_votes["yes_votes"] > approval_votes["no_votes"]
        
        # Update decision
        decision["approval_votes"] = approval_votes
        decision["stage"] = DecisionStage.APPROVE.value
        decision["updated_at"] = time.time()
        decision["pipeline_state"]["approve"] = {
            "completed": True,
            "timestamp": time.time(),
            "approved": approval_votes["approved"]
        }
        
        # Store in database
        self.conn.execute("""
            UPDATE decisions
            SET stage = ?, approval_votes = ?, updated_at = ?
            WHERE id = ?
        """, (
            DecisionStage.APPROVE.value,
            json.dumps(approval_votes),
            time.time(),
            decision_id
        ))
        
        # Record each voter
        for voter in voters:
            self.conn.execute("""
                INSERT INTO decision_participants
                (decision_id, agent_id, role, vote, reasoning, timestamp)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                decision_id,
                voter.get("agent_id"),
                "voter",
                voter.get("vote"),
                voter.get("reasoning", ""),
                time.time()
            ))
        
        self.conn.commit()
        
        # Auto-fail if not approved
        if not approval_votes["approved"]:
            self._fail_decision(decision_id, "Failed approval vote")
        
        return approval_votes
    
    def execute(self, decision_id: str, executor: str, 
                execution_plan: Dict) -> Dict:
        """Stage 4: EXECUTE - Implement the decision"""
        if decision_id not in self.active_decisions:
            raise ValueError(f"Decision {decision_id} not found")
        
        decision = self.active_decisions[decision_id]
        
        if decision["stage"] != DecisionStage.APPROVE.value:
            raise ValueError(f"Decision must be in APPROVE stage, currently in {decision['stage']}")
        
        # Process execution
        execution_log = {
            "executor": executor,
            "timestamp": time.time(),
            "plan": execution_plan,
            "steps_completed": [],
            "errors": [],
            "status": "in_progress"
        }
        
        # Simulate execution steps
        for step in execution_plan.get("steps", []):
            try:
                # In real implementation, would execute actual steps
                execution_log["steps_completed"].append({
                    "step": step,
                    "timestamp": time.time(),
                    "result": "simulated_success"
                })
            except Exception as e:
                execution_log["errors"].append({
                    "step": step,
                    "error": str(e),
                    "timestamp": time.time()
                })
        
        # Determine execution success
        execution_log["status"] = "completed" if not execution_log["errors"] else "failed"
        
        # Update decision
        decision["execution_log"] = execution_log
        decision["stage"] = DecisionStage.EXECUTE.value
        decision["updated_at"] = time.time()
        decision["pipeline_state"]["execute"] = {
            "completed": True,
            "timestamp": time.time(),
            "status": execution_log["status"]
        }
        
        # Store in database
        self.conn.execute("""
            UPDATE decisions
            SET stage = ?, execution_log = ?, updated_at = ?
            WHERE id = ?
        """, (
            DecisionStage.EXECUTE.value,
            json.dumps(execution_log),
            time.time(),
            decision_id
        ))
        
        # Record executor
        self.conn.execute("""
            INSERT INTO decision_participants
            (decision_id, agent_id, role, timestamp)
            VALUES (?, ?, ?, ?)
        """, (decision_id, executor, "executor", time.time()))
        
        self.conn.commit()
        
        # Auto-fail if execution failed
        if execution_log["status"] == "failed":
            self._fail_decision(decision_id, "Execution failed")
        
        return execution_log
    
    def verify(self, decision_id: str, verifier: str, 
               verification: Dict) -> Dict:
        """Stage 5: VERIFY - Verify the execution met success criteria"""
        if decision_id not in self.active_decisions:
            raise ValueError(f"Decision {decision_id} not found")
        
        decision = self.active_decisions[decision_id]
        
        if decision["stage"] != DecisionStage.EXECUTE.value:
            raise ValueError(f"Decision must be in EXECUTE stage, currently in {decision['stage']}")
        
        # Process verification
        verification_results = {
            "verifier": verifier,
            "timestamp": time.time(),
            "success_criteria_met": {},
            "evidence": verification.get("evidence", []),
            "verdict": "PENDING"
        }
        
        # Check each success criterion
        proposal = decision["proposal"]
        for criterion in proposal.get("success_criteria", []):
            # In real implementation, would check actual results
            verification_results["success_criteria_met"][criterion] = \
                verification.get("criteria_results", {}).get(criterion, False)
        
        # Determine overall verification
        criteria_met = all(verification_results["success_criteria_met"].values())
        verification_results["verdict"] = "VERIFIED" if criteria_met else "FAILED"
        
        # Update decision
        decision["verification_results"] = verification_results
        decision["stage"] = DecisionStage.VERIFY.value
        decision["updated_at"] = time.time()
        decision["pipeline_state"]["verify"] = {
            "completed": True,
            "timestamp": time.time(),
            "verdict": verification_results["verdict"]
        }
        
        # Store in database
        self.conn.execute("""
            UPDATE decisions
            SET stage = ?, verification_results = ?, updated_at = ?
            WHERE id = ?
        """, (
            DecisionStage.VERIFY.value,
            json.dumps(verification_results),
            time.time(),
            decision_id
        ))
        
        # Record verifier
        self.conn.execute("""
            INSERT INTO decision_participants
            (decision_id, agent_id, role, vote, timestamp)
            VALUES (?, ?, ?, ?, ?)
        """, (
            decision_id,
            verifier,
            "verifier",
            verification_results["verdict"],
            time.time()
        ))
        
        # Record metrics
        self._record_metrics(decision_id, {
            "verification_time": time.time() - decision["created_at"],
            "criteria_met_ratio": sum(1 for v in verification_results["success_criteria_met"].values() if v) / 
                                 len(verification_results["success_criteria_met"]) if verification_results["success_criteria_met"] else 0
        })
        
        self.conn.commit()
        
        # Auto-fail if verification failed
        if verification_results["verdict"] == "FAILED":
            self._fail_decision(decision_id, "Verification failed")
        
        return verification_results
    
    def document(self, decision_id: str, documenter: str, 
                 documentation: Dict) -> Dict:
        """Stage 6: DOCUMENT - Create permanent record of the decision"""
        if decision_id not in self.active_decisions:
            raise ValueError(f"Decision {decision_id} not found")
        
        decision = self.active_decisions[decision_id]
        
        if decision["stage"] != DecisionStage.VERIFY.value:
            raise ValueError(f"Decision must be in VERIFY stage, currently in {decision['stage']}")
        
        # Create comprehensive documentation
        full_documentation = {
            "documenter": documenter,
            "timestamp": time.time(),
            "decision_summary": documentation.get("summary", ""),
            "lessons_learned": documentation.get("lessons_learned", []),
            "future_recommendations": documentation.get("future_recommendations", []),
            "artifacts": documentation.get("artifacts", []),
            "full_pipeline_history": decision["pipeline_state"],
            "total_duration": time.time() - decision["created_at"]
        }
        
        # Update decision
        decision["documentation"] = full_documentation
        decision["stage"] = DecisionStage.COMPLETE.value
        decision["completed_at"] = time.time()
        decision["status"] = "complete"
        decision["pipeline_state"]["document"] = {
            "completed": True,
            "timestamp": time.time()
        }
        
        # Store in database
        self.conn.execute("""
            UPDATE decisions
            SET stage = ?, documentation = ?, completed_at = ?, status = ?, updated_at = ?
            WHERE id = ?
        """, (
            DecisionStage.COMPLETE.value,
            json.dumps(full_documentation),
            time.time(),
            "complete",
            time.time(),
            decision_id
        ))
        
        # Record documenter
        self.conn.execute("""
            INSERT INTO decision_participants
            (decision_id, agent_id, role, timestamp)
            VALUES (?, ?, ?, ?)
        """, (decision_id, documenter, "documenter", time.time()))
        
        # Record final metrics
        self._record_metrics(decision_id, {
            "total_duration": full_documentation["total_duration"],
            "participant_count": self._count_participants(decision_id),
            "stage_count": 6  # All stages completed
        })
        
        self.conn.commit()
        
        # Move to history
        self.decision_history.append(decision)
        del self.active_decisions[decision_id]
        
        return full_documentation
    
    def _fail_decision(self, decision_id: str, reason: str):
        """Mark a decision as failed"""
        if decision_id in self.active_decisions:
            decision = self.active_decisions[decision_id]
            decision["stage"] = DecisionStage.FAILED.value
            decision["status"] = "failed"
            decision["failure_reason"] = reason
            decision["completed_at"] = time.time()
            
            self.conn.execute("""
                UPDATE decisions
                SET stage = ?, status = ?, completed_at = ?, updated_at = ?
                WHERE id = ?
            """, (
                DecisionStage.FAILED.value,
                "failed",
                time.time(),
                time.time(),
                decision_id
            ))
            
            self.conn.commit()
            
            # Move to history
            self.decision_history.append(decision)
            del self.active_decisions[decision_id]
    
    def _record_metrics(self, decision_id: str, metrics: Dict):
        """Record metrics for a decision"""
        for name, value in metrics.items():
            self.conn.execute("""
                INSERT INTO decision_metrics
                (decision_id, metric_name, metric_value, timestamp)
                VALUES (?, ?, ?, ?)
            """, (decision_id, name, value, time.time()))
    
    def _count_participants(self, decision_id: str) -> int:
        """Count unique participants in a decision"""
        cursor = self.conn.execute("""
            SELECT COUNT(DISTINCT agent_id)
            FROM decision_participants
            WHERE decision_id = ?
        """, (decision_id,))
        return cursor.fetchone()[0]
    
    def get_decision_status(self, decision_id: str) -> Dict:
        """Get current status of a decision"""
        if decision_id in self.active_decisions:
            return self.active_decisions[decision_id]
        
        # Check database for completed/failed decisions
        cursor = self.conn.execute("""
            SELECT * FROM decisions WHERE id = ?
        """, (decision_id,))
        
        row = cursor.fetchone()
        if row:
            return {
                "id": row[0],
                "type": row[1],
                "stage": row[2],
                "status": row[13],
                "created_at": row[9],
                "updated_at": row[10],
                "completed_at": row[11]
            }
        
        return None
    
    def get_pipeline_metrics(self) -> Dict:
        """Get overall pipeline metrics"""
        cursor = self.conn.execute("""
            SELECT 
                COUNT(*) as total_decisions,
                COUNT(CASE WHEN status = 'complete' THEN 1 END) as completed,
                COUNT(CASE WHEN status = 'failed' THEN 1 END) as failed,
                COUNT(CASE WHEN status = 'active' THEN 1 END) as active,
                AVG(CASE WHEN completed_at IS NOT NULL 
                    THEN completed_at - created_at END) as avg_duration
            FROM decisions
        """)
        
        row = cursor.fetchone()
        
        return {
            "total_decisions": row[0],
            "completed": row[1],
            "failed": row[2],
            "active": row[3],
            "avg_duration_seconds": row[4],
            "success_rate": row[1] / row[0] if row[0] > 0 else 0
        }