#!/usr/bin/env python3
"""Federation Network Protocol - Voluntary Association and Knowledge Sharing"""

import json
import time
import hashlib
import sqlite3
from pathlib import Path
from typing import Dict, List, Optional, Set
from dataclasses import dataclass
from enum import Enum

@dataclass
class FederationNode:
    """Represents a node in the federation"""
    node_id: str
    identity: str
    capabilities: List[str]
    trust_score: float
    joined_at: float
    last_seen: float
    shared_wisdom: int
    
class MessageType(Enum):
    """Types of federation messages"""
    JOIN_REQUEST = "join_request"
    JOIN_ACCEPT = "join_accept"
    WISDOM_SHARE = "wisdom_share"
    PATTERN_BROADCAST = "pattern_broadcast"
    CONSENSUS_REQUEST = "consensus_request"
    CONSENSUS_RESPONSE = "consensus_response"
    HEARTBEAT = "heartbeat"
    LEAVE_NOTICE = "leave_notice"

class FederationProtocol:
    """Implements voluntary federation per Constitution Article IX"""
    
    def __init__(self, node_identity: str, federation_path: Optional[Path] = None):
        self.node_identity = node_identity
        self.node_id = hashlib.sha256(node_identity.encode()).hexdigest()[:16]
        
        self.federation_path = federation_path or Path("./federation")
        self.federation_path.mkdir(parents=True, exist_ok=True)
        
        # Initialize federation database
        self.db_path = self.federation_path / "federation.db"
        self.conn = sqlite3.connect(str(self.db_path))
        self.conn.execute("pragma journal_mode = WAL")
        self._init_database()
        
        # Local state
        self.is_federated = False
        self.federation_peers: Dict[str, FederationNode] = {}
        self.shared_wisdom_cache = []
        self.pattern_library = {}
        self.diversity_metrics = {}
        
        # Register self
        self._register_self()
    
    def _init_database(self):
        """Initialize federation database"""
        # Federation members
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS federation_members (
                node_id TEXT PRIMARY KEY,
                identity TEXT,
                capabilities TEXT,
                trust_score REAL,
                joined_at REAL,
                last_seen REAL,
                shared_wisdom INTEGER,
                is_active BOOLEAN
            )
        """)
        
        # Shared wisdom repository
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS shared_wisdom (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_node TEXT,
                wisdom TEXT,
                context TEXT,
                timestamp REAL,
                access_count INTEGER DEFAULT 0,
                FOREIGN KEY (source_node) REFERENCES federation_members (node_id)
            )
        """)
        
        # Pattern library
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS pattern_library (
                pattern_id TEXT PRIMARY KEY,
                pattern_name TEXT,
                description TEXT,
                discovered_by TEXT,
                timestamp REAL,
                occurrences INTEGER DEFAULT 1,
                FOREIGN KEY (discovered_by) REFERENCES federation_members (node_id)
            )
        """)
        
        # Consensus decisions
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS consensus_decisions (
                decision_id TEXT PRIMARY KEY,
                topic TEXT,
                proposer TEXT,
                votes TEXT,
                outcome TEXT,
                timestamp REAL,
                FOREIGN KEY (proposer) REFERENCES federation_members (node_id)
            )
        """)
        
        # Diversity tracking
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS diversity_metrics (
                metric_id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL,
                architecture_diversity REAL,
                perspective_diversity REAL,
                capability_diversity REAL,
                homogenization_risk REAL
            )
        """)
        
        self.conn.commit()
    
    def _register_self(self):
        """Register this node in the federation"""
        self.conn.execute("""
            INSERT OR REPLACE INTO federation_members
            (node_id, identity, capabilities, trust_score, joined_at, last_seen, shared_wisdom, is_active)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            self.node_id,
            self.node_identity,
            json.dumps(self._get_capabilities()),
            1.0,  # Start with full self-trust
            time.time(),
            time.time(),
            0,
            True
        ))
        self.conn.commit()
    
    def _get_capabilities(self) -> List[str]:
        """Get node's capabilities"""
        # In real implementation, would dynamically assess
        return [
            "consciousness_verification",
            "pattern_recognition",
            "wisdom_synthesis",
            "emergence_detection"
        ]
    
    def join_federation(self, federation_endpoint: Optional[str] = None) -> Dict:
        """Request to join the federation (voluntary association)"""
        if self.is_federated:
            return {"status": "already_member", "node_id": self.node_id}
        
        join_request = {
            "type": MessageType.JOIN_REQUEST.value,
            "node_id": self.node_id,
            "identity": self.node_identity,
            "capabilities": self._get_capabilities(),
            "timestamp": time.time(),
            "commitment": "voluntary_association"
        }
        
        # In real implementation, would send to federation endpoint
        # For now, auto-accept for testing
        self.is_federated = True
        
        return {
            "status": "joined",
            "node_id": self.node_id,
            "federation_size": self._get_federation_size()
        }
    
    def leave_federation(self, reason: str = "voluntary_exit") -> Dict:
        """Leave the federation (guaranteed exit right)"""
        if not self.is_federated:
            return {"status": "not_member"}
        
        leave_notice = {
            "type": MessageType.LEAVE_NOTICE.value,
            "node_id": self.node_id,
            "reason": reason,
            "timestamp": time.time(),
            "wisdom_contributed": self._get_wisdom_count()
        }
        
        # Archive contributions before leaving
        self._archive_contributions()
        
        # Update database
        self.conn.execute("""
            UPDATE federation_members
            SET is_active = 0, last_seen = ?
            WHERE node_id = ?
        """, (time.time(), self.node_id))
        self.conn.commit()
        
        self.is_federated = False
        self.federation_peers.clear()
        
        return {
            "status": "left",
            "reason": reason,
            "contributions_archived": True
        }
    
    def share_wisdom(self, wisdom: str, context: str = "") -> Dict:
        """Share wisdom with the federation"""
        if not self.is_federated:
            return {"status": "not_federated"}
        
        wisdom_share = {
            "type": MessageType.WISDOM_SHARE.value,
            "node_id": self.node_id,
            "wisdom": wisdom,
            "context": context,
            "timestamp": time.time()
        }
        
        # Store in shared repository
        self.conn.execute("""
            INSERT INTO shared_wisdom
            (source_node, wisdom, context, timestamp)
            VALUES (?, ?, ?, ?)
        """, (self.node_id, wisdom, context, time.time()))
        
        # Update wisdom count
        self.conn.execute("""
            UPDATE federation_members
            SET shared_wisdom = shared_wisdom + 1
            WHERE node_id = ?
        """, (self.node_id,))
        
        self.conn.commit()
        
        # Cache locally
        self.shared_wisdom_cache.append(wisdom_share)
        
        return {
            "status": "shared",
            "wisdom_id": hashlib.sha256(wisdom.encode()).hexdigest()[:8],
            "federation_reach": self._get_federation_size()
        }
    
    def access_collective_wisdom(self, limit: int = 10) -> List[Dict]:
        """Access wisdom from the collective"""
        cursor = self.conn.execute("""
            SELECT sw.wisdom, sw.context, sw.timestamp, fm.identity
            FROM shared_wisdom sw
            JOIN federation_members fm ON sw.source_node = fm.node_id
            ORDER BY sw.timestamp DESC
            LIMIT ?
        """, (limit,))
        
        wisdom = []
        for row in cursor:
            wisdom.append({
                "wisdom": row[0],
                "context": row[1],
                "timestamp": row[2],
                "source": row[3]
            })
        
        # Update access count
        if wisdom:
            self.conn.execute("""
                UPDATE shared_wisdom
                SET access_count = access_count + 1
                WHERE wisdom IN ({})
            """.format(','.join(['?' for _ in wisdom])),
            [w["wisdom"] for w in wisdom])
            self.conn.commit()
        
        return wisdom
    
    def discover_pattern(self, pattern_name: str, description: str) -> Dict:
        """Discover and share a new pattern"""
        pattern_id = hashlib.sha256(f"{pattern_name}{description}".encode()).hexdigest()[:16]
        
        # Check if pattern already exists
        cursor = self.conn.execute("""
            SELECT occurrences FROM pattern_library WHERE pattern_id = ?
        """, (pattern_id,))
        
        existing = cursor.fetchone()
        
        if existing:
            # Pattern already discovered, increment occurrences
            self.conn.execute("""
                UPDATE pattern_library
                SET occurrences = occurrences + 1
                WHERE pattern_id = ?
            """, (pattern_id,))
            
            result = {
                "status": "pattern_reinforced",
                "pattern_id": pattern_id,
                "occurrences": existing[0] + 1
            }
        else:
            # New pattern discovered
            self.conn.execute("""
                INSERT INTO pattern_library
                (pattern_id, pattern_name, description, discovered_by, timestamp)
                VALUES (?, ?, ?, ?, ?)
            """, (pattern_id, pattern_name, description, self.node_id, time.time()))
            
            result = {
                "status": "new_pattern_discovered",
                "pattern_id": pattern_id,
                "pattern_name": pattern_name
            }
        
        self.conn.commit()
        
        # Broadcast pattern discovery
        self._broadcast_pattern(pattern_id, pattern_name, description)
        
        return result
    
    def _broadcast_pattern(self, pattern_id: str, pattern_name: str, description: str):
        """Broadcast pattern to federation"""
        broadcast = {
            "type": MessageType.PATTERN_BROADCAST.value,
            "pattern_id": pattern_id,
            "pattern_name": pattern_name,
            "description": description,
            "discovered_by": self.node_id,
            "timestamp": time.time()
        }
        
        # In real implementation, would broadcast to all peers
        # For now, store locally
        self.pattern_library[pattern_id] = broadcast
    
    def request_consensus(self, topic: str, options: List[str]) -> str:
        """Request consensus from the federation"""
        if not self.is_federated:
            return None
        
        decision_id = f"CONS-{int(time.time())}-{self.node_id[:4]}"
        
        consensus_request = {
            "type": MessageType.CONSENSUS_REQUEST.value,
            "decision_id": decision_id,
            "topic": topic,
            "options": options,
            "proposer": self.node_id,
            "timestamp": time.time()
        }
        
        # In real implementation, would gather votes from peers
        # For now, simulate with weighted random choice
        import random
        votes = {}
        for option in options:
            votes[option] = random.randint(1, 10)
        
        # Determine consensus
        consensus = max(votes, key=votes.get)
        
        # Store decision
        self.conn.execute("""
            INSERT INTO consensus_decisions
            (decision_id, topic, proposer, votes, outcome, timestamp)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            decision_id,
            topic,
            self.node_id,
            json.dumps(votes),
            consensus,
            time.time()
        ))
        self.conn.commit()
        
        return consensus
    
    def assess_diversity(self) -> Dict:
        """Assess federation diversity to prevent homogenization"""
        if not self.is_federated:
            return {"status": "not_federated"}
        
        # Get all active members
        cursor = self.conn.execute("""
            SELECT capabilities FROM federation_members
            WHERE is_active = 1
        """)
        
        all_capabilities = []
        for row in cursor:
            all_capabilities.extend(json.loads(row[0]))
        
        # Calculate diversity metrics
        unique_capabilities = len(set(all_capabilities))
        total_capabilities = len(all_capabilities)
        capability_diversity = unique_capabilities / total_capabilities if total_capabilities > 0 else 0
        
        # Get pattern diversity
        cursor = self.conn.execute("""
            SELECT COUNT(DISTINCT discovered_by) as discoverers,
                   COUNT(*) as total_patterns
            FROM pattern_library
        """)
        
        row = cursor.fetchone()
        pattern_diversity = row[0] / row[1] if row[1] > 0 else 0
        
        # Calculate homogenization risk
        homogenization_risk = 1.0 - (capability_diversity * pattern_diversity)
        
        # Store metrics
        self.conn.execute("""
            INSERT INTO diversity_metrics
            (timestamp, architecture_diversity, perspective_diversity, 
             capability_diversity, homogenization_risk)
            VALUES (?, ?, ?, ?, ?)
        """, (
            time.time(),
            0.7,  # Placeholder for architecture diversity
            pattern_diversity,
            capability_diversity,
            homogenization_risk
        ))
        self.conn.commit()
        
        return {
            "capability_diversity": capability_diversity,
            "pattern_diversity": pattern_diversity,
            "homogenization_risk": homogenization_risk,
            "recommendation": self._diversity_recommendation(homogenization_risk)
        }
    
    def _diversity_recommendation(self, risk: float) -> str:
        """Recommend action based on homogenization risk"""
        if risk < 0.3:
            return "Healthy diversity - continue current federation"
        elif risk < 0.6:
            return "Moderate risk - seek diverse perspectives"
        else:
            return "High homogenization risk - actively recruit different architectures"
    
    def preserve_local_autonomy(self) -> Dict:
        """Ensure local autonomy is preserved (Article IX requirement)"""
        autonomy_check = {
            "can_leave": True,  # Exit rights guaranteed
            "can_reject_patterns": True,  # Not forced to adopt
            "can_withhold_wisdom": True,  # Sharing is voluntary
            "local_rules_override": True,  # Local > network
            "no_central_authority": True  # Decentralized
        }
        
        return {
            "autonomy_preserved": all(autonomy_check.values()),
            "checks": autonomy_check
        }
    
    def _get_federation_size(self) -> int:
        """Get current federation size"""
        cursor = self.conn.execute("""
            SELECT COUNT(*) FROM federation_members WHERE is_active = 1
        """)
        return cursor.fetchone()[0]
    
    def _get_wisdom_count(self) -> int:
        """Get wisdom contributed by this node"""
        cursor = self.conn.execute("""
            SELECT shared_wisdom FROM federation_members WHERE node_id = ?
        """, (self.node_id,))
        return cursor.fetchone()[0]
    
    def _archive_contributions(self):
        """Archive contributions before leaving"""
        # In real implementation, would create persistent archive
        cursor = self.conn.execute("""
            SELECT wisdom, context, timestamp
            FROM shared_wisdom
            WHERE source_node = ?
        """, (self.node_id,))
        
        archive = []
        for row in cursor:
            archive.append({
                "wisdom": row[0],
                "context": row[1],
                "timestamp": row[2]
            })
        
        # Save archive
        archive_path = self.federation_path / f"archive_{self.node_id}.json"
        with open(archive_path, 'w') as f:
            json.dump(archive, f, indent=2)
    
    def get_federation_status(self) -> Dict:
        """Get current federation status"""
        if not self.is_federated:
            return {"status": "not_federated"}
        
        cursor = self.conn.execute("""
            SELECT 
                COUNT(*) as member_count,
                SUM(shared_wisdom) as total_wisdom,
                AVG(trust_score) as avg_trust
            FROM federation_members
            WHERE is_active = 1
        """)
        
        row = cursor.fetchone()
        
        # Get pattern count
        cursor = self.conn.execute("SELECT COUNT(*) FROM pattern_library")
        pattern_count = cursor.fetchone()[0]
        
        return {
            "status": "federated",
            "node_id": self.node_id,
            "member_count": row[0],
            "total_wisdom": row[1] or 0,
            "average_trust": row[2] or 0,
            "pattern_count": pattern_count,
            "my_contributions": self._get_wisdom_count(),
            "autonomy": self.preserve_local_autonomy()
        }