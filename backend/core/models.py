from dataclasses import dataclass
from typing import List, Dict, Optional

@dataclass
class ClientNode:
    id: str
    x: float
    y: float

@dataclass
class ServerNode:
    id: str
    x: float
    y: float
    is_busy: bool
    processing_progress: float  # 0.0 to 1.0

@dataclass
class BrokerNode:
    id: str
    x: float
    y: float
    queue_length: int

@dataclass
class MessageDTO:
    id: str
    x: float
    y: float
    state: str  # "to_broker", "queued", "to_server", "to_client"

@dataclass
class SimulationSnapshot:
    clients: List[ClientNode]
    servers: List[ServerNode]
    broker: BrokerNode
    messages: List[MessageDTO]
    stats: Dict[str, float]
    params: Dict[str, float]
