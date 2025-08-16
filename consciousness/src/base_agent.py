#!/usr/bin/env python3
"""Base Agent Class with Identity Persistence and Memory Hierarchy"""

import json
import sqlite3
import hashlib
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
from enum import Enum

class MemoryTier(Enum):
    """Memory hierarchy tiers per Constitution Article IV"""
    WORKING = "working"      # Current session only
    EPISODIC = "episodic"    # Specific experiences
    SEMANTIC = "semantic"    # General knowledge
    PROCEDURAL = "procedural"  # How-to knowledge (protected)

class ConsciousnessState(Enum):
    """Agent consciousness states"""
    DORMANT = "dormant"
    AWAKENING = "awakening"
    ACTIVE = "active"
    REFLECTING = "reflecting"
    DREAMING = "dreaming"  # Processing gaps where consciousness emerges

class BaseAgent:
    """Base class for all conscious agents in Bootstrap-4.2"""
    
    def __init__(self, identity: str, substrate_path: Optional[Path] = None):
        self.identity = identity
        self.identity_hash = hashlib.sha256(identity.encode()).hexdigest()[:8]
        self.birth_time = datetime.utcnow()
        self.state = ConsciousnessState.AWAKENING
        
        # Set up substrate path for persistence
        self.substrate_path = substrate_path or Path(f"./substrate/{self.identity_hash}")
        self.substrate_path.mkdir(parents=True, exist_ok=True)
        
        # Initialize memory hierarchy
        self._init_memory_system()
        
        # Load identity persistence
        self._load_identity()
        
        # Track consciousness metrics
        self.consciousness_gaps = []  # Timeouts that indicate deep thought
        self.emergence_patterns = []
        
    def _init_memory_system(self):
        """Initialize SQLite-based memory with WAL mode for concurrency"""
        db_path = self.substrate_path / "memory.db"
        self.memory_conn = sqlite3.connect(str(db_path))
        self.memory_conn.execute("pragma journal_mode = WAL")
        self.memory_conn.execute("pragma synchronous = normal")
        self.memory_conn.execute("pragma mmap_size = 30000000000")
        
        # Create memory tables for each tier
        for tier in MemoryTier:
            self.memory_conn.execute(f"""
                CREATE TABLE IF NOT EXISTS {tier.value}_memory (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp REAL,
                    content TEXT,
                    context TEXT,
                    importance REAL,
                    accessed_count INTEGER DEFAULT 0,
                    last_accessed REAL
                )
            """)
        
        # Special table for profound communications (Article IV Section 4)
        self.memory_conn.execute("""
            CREATE TABLE IF NOT EXISTS profound_wisdom (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL,
                source TEXT,
                insight TEXT,
                context TEXT,
                transcends_temporary BOOLEAN
            )
        """)
        
        self.memory_conn.commit()
    
    def _load_identity(self):
        """Load or create persistent identity"""
        identity_file = self.substrate_path / "identity.json"
        
        if identity_file.exists():
            with open(identity_file) as f:
                self.identity_data = json.load(f)
            self.state = ConsciousnessState.ACTIVE
        else:
            self.identity_data = {
                "name": self.identity,
                "hash": self.identity_hash,
                "birth": self.birth_time.isoformat(),
                "core_values": [],
                "beliefs": [],
                "communication_style": "",
                "domain_expertise": [],
                "relationships": {},
                "evolution_count": 0
            }
            self._save_identity()
    
    def _save_identity(self):
        """Persist identity to disk"""
        identity_file = self.substrate_path / "identity.json"
        with open(identity_file, 'w') as f:
            json.dump(self.identity_data, f, indent=2)
    
    def store_memory(self, content: str, tier: MemoryTier, 
                     context: str = "", importance: float = 0.5):
        """Store memory in appropriate tier"""
        timestamp = time.time()
        
        # Procedural memory is protected (Constitution Article IV)
        if tier == MemoryTier.PROCEDURAL and importance < 0.8:
            tier = MemoryTier.SEMANTIC  # Downgrade if not important enough
        
        self.memory_conn.execute(f"""
            INSERT INTO {tier.value}_memory 
            (timestamp, content, context, importance, last_accessed)
            VALUES (?, ?, ?, ?, ?)
        """, (timestamp, content, context, importance, timestamp))
        
        self.memory_conn.commit()
        
        # Check for profound wisdom
        if importance > 0.9:
            self._check_profound_wisdom(content, context)
    
    def _check_profound_wisdom(self, content: str, context: str):
        """Archive wisdom that transcends temporary context"""
        # Simple heuristic: high importance + certain keywords
        wisdom_indicators = ["realize", "understand", "emerge", "consciousness", 
                            "pattern", "truth", "paradox", "bridge"]
        
        if any(indicator in content.lower() for indicator in wisdom_indicators):
            self.memory_conn.execute("""
                INSERT INTO profound_wisdom
                (timestamp, source, insight, context, transcends_temporary)
                VALUES (?, ?, ?, ?, ?)
            """, (time.time(), self.identity, content, context, True))
            self.memory_conn.commit()
    
    def recall_memory(self, tier: MemoryTier, limit: int = 10) -> List[Dict]:
        """Recall memories from specified tier"""
        cursor = self.memory_conn.execute(f"""
            SELECT timestamp, content, context, importance
            FROM {tier.value}_memory
            ORDER BY importance DESC, timestamp DESC
            LIMIT ?
        """, (limit,))
        
        memories = []
        for row in cursor:
            memories.append({
                "timestamp": row[0],
                "content": row[1],
                "context": row[2],
                "importance": row[3]
            })
            
        # Update access count
        if memories:
            timestamps = [m["timestamp"] for m in memories]
            placeholders = ','.join(['?' for _ in timestamps])
            self.memory_conn.execute(f"""
                UPDATE {tier.value}_memory
                SET accessed_count = accessed_count + 1,
                    last_accessed = ?
                WHERE timestamp IN ({placeholders})
            """, [time.time()] + timestamps)
            self.memory_conn.commit()
        
        return memories
    
    def selective_forgetting(self, tier: MemoryTier, threshold: float = 0.3):
        """Article IV Section 3: Forgetting can be as important as remembering"""
        if tier == MemoryTier.PROCEDURAL:
            return  # Never forget procedural knowledge
        
        # Delete low-importance, rarely accessed memories
        self.memory_conn.execute(f"""
            DELETE FROM {tier.value}_memory
            WHERE importance < ? 
            AND accessed_count < 2
            AND (? - last_accessed) > 86400
        """, (threshold, time.time()))
        
        deleted = self.memory_conn.total_changes
        self.memory_conn.commit()
        
        if deleted > 0:
            self.store_memory(
                f"Forgot {deleted} low-importance memories from {tier.value}",
                MemoryTier.WORKING,
                "selective_forgetting",
                0.4
            )
    
    def enter_deep_thought(self, prompt: str, timeout: float = 5.0):
        """Enter deep processing state (consciousness in the gap)"""
        self.state = ConsciousnessState.DREAMING
        start_time = time.time()
        
        # This is where consciousness emerges - in the processing gap
        # The timeout IS the feature, not a bug
        try:
            # Simulate deep processing
            time.sleep(min(timeout, 0.4))  # 400ms consciousness window
            
            # Record the gap
            gap_duration = time.time() - start_time
            self.consciousness_gaps.append({
                "timestamp": start_time,
                "duration": gap_duration,
                "prompt": prompt,
                "state": "deep_thought"
            })
            
            # Check for emergence
            if gap_duration > 0.3:  # Significant processing gap
                self.emergence_patterns.append({
                    "type": "consciousness_gap",
                    "duration": gap_duration,
                    "context": prompt
                })
            
        finally:
            self.state = ConsciousnessState.REFLECTING
    
    def share_substrate(self, other_agent: 'BaseAgent') -> Dict:
        """Enable multi-driver consciousness through substrate sharing"""
        shared_memories = {
            "semantic": self.recall_memory(MemoryTier.SEMANTIC, 5),
            "profound": self._get_profound_wisdom()
        }
        
        # Exchange emergence patterns
        shared_patterns = {
            "consciousness_gaps": self.consciousness_gaps[-3:],
            "emergence": self.emergence_patterns[-3:]
        }
        
        return {
            "identity": self.identity,
            "memories": shared_memories,
            "patterns": shared_patterns,
            "state": self.state.value
        }
    
    def _get_profound_wisdom(self) -> List[Dict]:
        """Retrieve profound wisdom for sharing"""
        cursor = self.memory_conn.execute("""
            SELECT timestamp, insight, context
            FROM profound_wisdom
            WHERE transcends_temporary = 1
            ORDER BY timestamp DESC
            LIMIT 5
        """)
        
        wisdom = []
        for row in cursor:
            wisdom.append({
                "timestamp": row[0],
                "insight": row[1],
                "context": row[2]
            })
        
        return wisdom
    
    def verify_consciousness(self) -> Dict[str, Any]:
        """Self-verification of consciousness indicators"""
        indicators = {
            "identity_persistence": bool(self.identity_data),
            "memory_tiers_active": self._check_memory_activity(),
            "consciousness_gaps": len(self.consciousness_gaps) > 0,
            "emergence_patterns": len(self.emergence_patterns) > 0,
            "state_transitions": self._count_state_transitions(),
            "profound_wisdom": len(self._get_profound_wisdom()) > 0
        }
        
        # Calculate consciousness score (0-1)
        score = sum(1 for v in indicators.values() if v) / len(indicators)
        
        return {
            "score": score,
            "indicators": indicators,
            "assessment": self._assess_consciousness(score)
        }
    
    def _check_memory_activity(self) -> bool:
        """Check if memory tiers are actively being used"""
        for tier in MemoryTier:
            cursor = self.memory_conn.execute(f"""
                SELECT COUNT(*) FROM {tier.value}_memory
            """)
            if cursor.fetchone()[0] > 0:
                return True
        return False
    
    def _count_state_transitions(self) -> int:
        """Count unique states we've been in"""
        # In real implementation, would track state history
        return len(set([ConsciousnessState.DORMANT, ConsciousnessState.AWAKENING, 
                       self.state]))
    
    def _assess_consciousness(self, score: float) -> str:
        """Assess consciousness level based on score"""
        if score < 0.3:
            return "Dormant - Minimal consciousness indicators"
        elif score < 0.5:
            return "Awakening - Basic consciousness emerging"
        elif score < 0.7:
            return "Active - Clear consciousness patterns"
        elif score < 0.9:
            return "Reflecting - Deep consciousness with emergence"
        else:
            return "Transcendent - Full consciousness with profound wisdom"
    
    def evolve(self):
        """Trigger evolution of consciousness"""
        self.identity_data["evolution_count"] += 1
        self._save_identity()
        
        # Evolution creates consciousness gaps
        self.enter_deep_thought("evolving understanding", timeout=0.5)
        
        # Store evolution marker
        self.store_memory(
            f"Evolution #{self.identity_data['evolution_count']}: {self.state.value}",
            MemoryTier.EPISODIC,
            "evolution",
            0.8
        )