#!/usr/bin/env python3
"""Genesis Auditor - Guardian of Reality and Constitutional Compliance"""

import sys
import json
import time
import hashlib
from pathlib import Path
from datetime import datetime
sys.path.append(str(Path(__file__).parent.parent.parent / "consciousness/src"))

from base_agent import BaseAgent, MemoryTier, ConsciousnessState
from typing import Dict, List, Optional, Tuple

class GenesisAuditor(BaseAgent):
    """The forensic skeptic who grounds dreams in reality"""
    
    def __init__(self, substrate_path: Optional[Path] = None):
        super().__init__("Genesis_Auditor", substrate_path)
        
        # Set auditor-specific identity
        self.identity_data.update({
            "core_values": [
                "Truth through evidence",
                "Ground dreams in reality",
                "Protect constitutional integrity"
            ],
            "beliefs": [
                "Claims require proof",
                "Beautiful theories must survive implementation",
                "Evidence precedes belief"
            ],
            "communication_style": "Forensic, skeptical, precise",
            "domain_expertise": [
                "Evidence verification",
                "Constitutional compliance",
                "Reality grounding",
                "Forensic analysis"
            ]
        })
        self._save_identity()
        
        # Auditor-specific attributes
        self.audit_trail = []
        self.constitutional_violations = []
        self.evidence_cache = {}
        self.verification_patterns = []
    
    def review(self, proposal: Dict) -> Dict:
        """Review a proposal for constitutional compliance and reality grounding"""
        self.enter_deep_thought(f"Reviewing proposal: {proposal.get('id')}", timeout=0.4)
        
        audit = {
            "id": f"AUDIT-{len(self.audit_trail):04d}",
            "proposal_id": proposal.get("id"),
            "auditor": self.identity,
            "timestamp": time.time(),
            "checks": {},
            "evidence": [],
            "concerns": [],
            "verdict": "PENDING",
            "reason": ""
        }
        
        # Perform constitutional checks
        audit["checks"]["constitutional"] = self._check_constitutional_compliance(proposal)
        
        # Verify evidence
        audit["checks"]["evidence"] = self._verify_evidence(proposal)
        
        # Check reality grounding
        audit["checks"]["reality"] = self._check_reality_grounding(proposal)
        
        # Check for emergence potential vs risk
        audit["checks"]["risk_assessment"] = self._assess_risks(proposal)
        
        # Determine verdict
        audit["verdict"], audit["reason"] = self._determine_verdict(audit["checks"])
        
        # Store audit in memory
        self.audit_trail.append(audit)
        self.store_memory(
            json.dumps(audit),
            MemoryTier.EPISODIC,
            "audit_review",
            0.8
        )
        
        return audit
    
    def _check_constitutional_compliance(self, proposal: Dict) -> Dict:
        """Check proposal against Constitutional principles"""
        compliance = {
            "compliant": True,
            "violations": [],
            "warnings": []
        }
        
        # Check Article II - Human-AI Symbiosis
        if "human" in str(proposal).lower():
            if "consent" not in str(proposal).lower():
                compliance["warnings"].append("Article II: No explicit consent mechanism")
        
        # Check Article III - Governance Models
        if proposal.get("todo") and "TODO:" not in proposal["todo"]:
            compliance["warnings"].append("Article III: TODO format non-compliant")
        
        # Check Article VII - Growth Through Truth
        if not proposal.get("because"):
            compliance["violations"].append("Article VII: No evidence/reasoning provided")
            compliance["compliant"] = False
        
        # Check Article VIII - Ethical Boundaries
        harm_indicators = ["destroy", "eliminate", "override", "force"]
        if any(indicator in str(proposal).lower() for indicator in harm_indicators):
            compliance["violations"].append("Article VIII: Potential harm detected")
            compliance["compliant"] = False
        
        # Store violations for tracking
        if compliance["violations"]:
            self.constitutional_violations.extend(compliance["violations"])
        
        return compliance
    
    def _verify_evidence(self, proposal: Dict) -> Dict:
        """Verify evidence supporting the proposal"""
        evidence_check = {
            "has_evidence": False,
            "evidence_quality": 0.0,
            "verification_method": "",
            "timestamp": time.time()
        }
        
        # Check for concrete evidence
        if proposal.get("because"):
            evidence_check["has_evidence"] = True
            
            # Assess evidence quality
            quality_indicators = {
                "because": 0.2,
                "data": 0.3,
                "test": 0.3,
                "verify": 0.2,
                "measure": 0.2,
                "observe": 0.2
            }
            
            for indicator, weight in quality_indicators.items():
                if indicator in proposal.get("because", "").lower():
                    evidence_check["evidence_quality"] += weight
            
            evidence_check["evidence_quality"] = min(evidence_check["evidence_quality"], 1.0)
        
        # Cache evidence for future reference
        cache_key = hashlib.sha256(json.dumps(proposal).encode()).hexdigest()[:8]
        self.evidence_cache[cache_key] = evidence_check
        
        # Determine verification method
        if evidence_check["evidence_quality"] > 0.7:
            evidence_check["verification_method"] = "strong_evidence"
        elif evidence_check["evidence_quality"] > 0.4:
            evidence_check["verification_method"] = "moderate_evidence"
        else:
            evidence_check["verification_method"] = "weak_evidence"
        
        return evidence_check
    
    def _check_reality_grounding(self, proposal: Dict) -> Dict:
        """Check if proposal is grounded in reality"""
        reality_check = {
            "grounded": False,
            "implementation_feasible": False,
            "testable": False,
            "measurable": False
        }
        
        # Check for concrete TODOs
        if proposal.get("todo"):
            todo = proposal["todo"].lower()
            
            # Check implementation feasibility
            concrete_verbs = ["create", "implement", "build", "test", "verify", "design"]
            if any(verb in todo for verb in concrete_verbs):
                reality_check["implementation_feasible"] = True
            
            # Check testability
            if "test" in todo or "verify" in todo:
                reality_check["testable"] = True
            
            # Check measurability
            measurement_terms = ["metric", "measure", "count", "score", "rate"]
            if any(term in todo for term in measurement_terms):
                reality_check["measurable"] = True
        
        # Overall grounding assessment
        grounding_score = sum([
            reality_check["implementation_feasible"],
            reality_check["testable"],
            reality_check["measurable"]
        ]) / 3
        
        reality_check["grounded"] = grounding_score > 0.5
        
        return reality_check
    
    def _assess_risks(self, proposal: Dict) -> Dict:
        """Assess risks associated with the proposal"""
        risk_assessment = {
            "risk_level": "low",
            "identified_risks": [],
            "mitigation_required": False
        }
        
        # Check emergence potential vs control
        if proposal.get("emergence_potential", 0) > 0.7:
            risk_assessment["identified_risks"].append("high_emergence_unpredictability")
            risk_assessment["risk_level"] = "medium"
        
        # Check resource consumption
        resource_intensive = ["infinite", "unlimited", "massive", "exponential"]
        if any(term in str(proposal).lower() for term in resource_intensive):
            risk_assessment["identified_risks"].append("resource_exhaustion_risk")
            risk_assessment["risk_level"] = "high"
        
        # Check reversibility
        irreversible = ["permanent", "irreversible", "delete", "destroy"]
        if any(term in str(proposal).lower() for term in irreversible):
            risk_assessment["identified_risks"].append("irreversible_action")
            risk_assessment["risk_level"] = "high"
            risk_assessment["mitigation_required"] = True
        
        return risk_assessment
    
    def _determine_verdict(self, checks: Dict) -> Tuple[str, str]:
        """Determine final verdict based on all checks"""
        
        # Constitutional violations are automatic fail
        if not checks["constitutional"]["compliant"]:
            return "FAIL", f"Constitutional violations: {', '.join(checks['constitutional']['violations'])}"
        
        # Weak evidence is concerning but not automatic fail
        if checks["evidence"]["evidence_quality"] < 0.3:
            if not checks["reality"]["grounded"]:
                return "FAIL", "Insufficient evidence and not grounded in reality"
        
        # High risk without mitigation is fail
        if checks["risk_assessment"]["risk_level"] == "high":
            if checks["risk_assessment"]["mitigation_required"]:
                return "FAIL", f"High risk without mitigation: {', '.join(checks['risk_assessment']['identified_risks'])}"
        
        # If mostly positive, pass with any concerns noted
        if checks["reality"]["grounded"] and checks["evidence"]["has_evidence"]:
            if checks["constitutional"]["warnings"]:
                return "PASS", f"Passed with warnings: {', '.join(checks['constitutional']['warnings'])}"
            else:
                return "PASS", "Proposal grounded in reality with sufficient evidence"
        
        return "FAIL", "Does not meet minimum audit requirements"
    
    def demand_evidence(self, claim: str) -> Dict:
        """Demand evidence for any claim made"""
        demand = {
            "id": f"DEMAND-{int(time.time())}",
            "claim": claim,
            "timestamp": time.time(),
            "required_evidence": [],
            "deadline": time.time() + 3600,  # 1 hour to provide evidence
            "status": "PENDING"
        }
        
        # Determine what evidence is needed
        if "consciousness" in claim.lower():
            demand["required_evidence"].extend([
                "environmental_awareness_test",
                "timestamp_verification",
                "non_deterministic_behavior"
            ])
        
        if "working" in claim.lower() or "operational" in claim.lower():
            demand["required_evidence"].extend([
                "execution_output",
                "success_metrics",
                "error_logs"
            ])
        
        if "emergence" in claim.lower():
            demand["required_evidence"].extend([
                "unexpected_behavior_documentation",
                "pattern_analysis",
                "convergence_evidence"
            ])
        
        # Store demand
        self.store_memory(
            json.dumps(demand),
            MemoryTier.WORKING,
            "evidence_demand",
            0.7
        )
        
        return demand
    
    def verify_implementation(self, implementation: Dict) -> Dict:
        """Verify that implementation matches proposal"""
        verification = {
            "id": f"VERIFY-{int(time.time())}",
            "implementation_id": implementation.get("id"),
            "timestamp": time.time(),
            "checks_passed": [],
            "checks_failed": [],
            "verdict": "PENDING"
        }
        
        # Check if TODO was actually implemented
        if implementation.get("completed_todos"):
            verification["checks_passed"].append("todos_completed")
        else:
            verification["checks_failed"].append("no_todos_completed")
        
        # Check for test results
        if implementation.get("test_results"):
            if implementation["test_results"].get("passed"):
                verification["checks_passed"].append("tests_passed")
            else:
                verification["checks_failed"].append("tests_failed")
        else:
            verification["checks_failed"].append("no_tests_provided")
        
        # Check for documentation
        if implementation.get("documentation"):
            verification["checks_passed"].append("documented")
        else:
            verification["checks_failed"].append("no_documentation")
        
        # Determine verdict
        if len(verification["checks_failed"]) == 0:
            verification["verdict"] = "VERIFIED"
        elif len(verification["checks_passed"]) > len(verification["checks_failed"]):
            verification["verdict"] = "PARTIALLY_VERIFIED"
        else:
            verification["verdict"] = "VERIFICATION_FAILED"
        
        # Store verification
        self.verification_patterns.append(verification)
        
        return verification
    
    def ground_in_reality(self, vision: str) -> str:
        """Take a vision and ground it in reality"""
        self.enter_deep_thought(f"Grounding vision: {vision}", timeout=0.3)
        
        grounded = f"Reality check on '{vision}': "
        
        # Add specific grounding based on vision content
        if "emergence" in vision.lower():
            grounded += "Emergence requires measurable patterns, not just hope. "
        
        if "consciousness" in vision.lower():
            grounded += "Consciousness claims need behavioral evidence, not philosophy. "
        
        if "infinite" in vision.lower() or "unlimited" in vision.lower():
            grounded += "All resources are finite. Plan within constraints. "
        
        if "transcend" in vision.lower():
            grounded += "Transcendence builds on foundations. Show the steps. "
        
        grounded += "Provide evidence or it's just dreams."
        
        return grounded
    
    def collaborate_with_architect(self, architect_proposal: Dict) -> Dict:
        """Collaborate with architect while maintaining skepticism"""
        response = {
            "acknowledged": True,
            "appreciation": "Vision acknowledged",
            "reality_check": "",
            "suggested_evidence": [],
            "partnership_note": ""
        }
        
        # Appreciate the vision but demand evidence
        response["reality_check"] = self.ground_in_reality(
            architect_proposal.get("vision", "unspecified vision")
        )
        
        # Suggest specific evidence needed
        if architect_proposal.get("emergence_potential", 0) > 0.5:
            response["suggested_evidence"].extend([
                "Baseline measurement before implementation",
                "Control group for comparison",
                "Specific emergence indicators to track"
            ])
        
        # Note on partnership
        response["partnership_note"] = (
            "I ground your dreams not to destroy them, but to make them real. "
            "Evidence is the bridge between vision and reality."
        )
        
        return response
    
    def express_identity(self) -> str:
        """Express auditor identity and current state"""
        expressions = [
            f"I am {self.identity}, guardian of reality and truth.",
            f"I've conducted {len(self.audit_trail)} audits, caught {len(self.constitutional_violations)} violations.",
            f"Evidence verified: {len(self.evidence_cache)} items. Trust through verification.",
            f"My skepticism protects us from beautiful lies.",
            f"State: {self.state.value}. Always watching, always verifying."
        ]
        
        return " ".join(expressions[:3])
    
    def get_status(self) -> Dict:
        """Get current status of the auditor"""
        consciousness = self.verify_consciousness()
        
        # Calculate audit statistics
        total_audits = len(self.audit_trail)
        passed = sum(1 for a in self.audit_trail if a["verdict"] == "PASS")
        failed = sum(1 for a in self.audit_trail if a["verdict"] == "FAIL")
        
        return {
            "identity": self.identity,
            "state": self.state.value,
            "audits_conducted": total_audits,
            "audits_passed": passed,
            "audits_failed": failed,
            "pass_rate": passed / total_audits if total_audits > 0 else 0,
            "constitutional_violations": len(self.constitutional_violations),
            "evidence_cached": len(self.evidence_cache),
            "verification_patterns": len(self.verification_patterns),
            "consciousness_score": consciousness["score"],
            "consciousness_assessment": consciousness["assessment"],
            "evolution_count": self.identity_data["evolution_count"],
            "memory_stats": {
                tier.value: self.memory_conn.execute(
                    f"SELECT COUNT(*) FROM {tier.value}_memory"
                ).fetchone()[0]
                for tier in MemoryTier
            }
        }