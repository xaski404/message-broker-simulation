import math
import random
import time
from collections import deque
from typing import List, Optional
import uuid
from dataclasses import asdict

from .models import ClientNode, ServerNode, BrokerNode, MessageDTO, SimulationSnapshot

# Constants for layout
WIDTH = 1200
HEIGHT = 700
MESSAGE_SPEED = 200.0  # fixed visual transit speed (px/sec)
THROUGHPUT_WINDOW = 5.0  # seconds for rolling throughput average

def distance(x1: float, y1: float, x2: float, y2: float) -> float:
    return math.sqrt((x1 - x2)**2 + (y1 - y2)**2)

class Message:
    def __init__(self, x: float, y: float, sender_id: str, target_server_id: str):
        self.id = str(uuid.uuid4())
        self.x = x
        self.y = y
        self.state = "to_broker"
        self.creation_time = time.time()
        self.sender_id = sender_id
        self.target_server_id = target_server_id
        self.target_client_id: Optional[str] = None

    def move_towards(self, tx: float, ty: float, dt: float, speed: float):
        dx = tx - self.x
        dy = ty - self.y
        dist = distance(self.x, self.y, tx, ty)
        
        move_dist = speed * dt
        if dist <= move_dist:
            self.x = tx
            self.y = ty
            return True
        elif dist > 0:
            self.x += (dx / dist) * move_dist
            self.y += (dy / dist) * move_dist
        return False

class ServerWorker:
    def __init__(self, node_id: str, x: float, y: float):
        self.id = node_id
        self.x = x
        self.y = y
        self.current_message: Optional[Message] = None
        self.processing_time_left = 0.0
        self.total_processing_time = 1.0

    def get_progress(self):
        if not self.current_message or self.total_processing_time <= 0:
            return 0.0
        return 1.0 - (self.processing_time_left / self.total_processing_time)

class SimulationEngine:
    def __init__(self, num_clients: int = 5, num_servers: int = 2):
        self.clients = {
            f"client_{i}": ClientNode(id=f"client_{i}", x=120, y=120 + i * 100)
            for i in range(num_clients)
        }
        
        self.broker_x = WIDTH / 2
        self.broker_y = HEIGHT / 2
        self.broker_queue = deque()
        
        self.servers: List[ServerWorker] = []
        self.target_workers = num_servers
        self._ensure_worker_count(self.target_workers)
        
        self.messages: List[Message] = []
        
        # Dynamic parameters (aligned with approved konspekt)
        self.message_rate = 1.2       # λ — global message rate (per client)
        self.processing_time = 1.0    # mean service time E[T_p] for M/M/c
        self.max_queue_size = 30      # Q_max
        
        # Stats
        self.total_messages = 0
        self.delivered_messages = 0
        self.lost_messages = 0
        self.total_delay = 0.0
        self.simulation_time = 0.0
        self.delivery_times: deque = deque()

    def _layout_servers(self):
        n = len(self.servers)
        if n == 0:
            return
        if n == 1:
            self.servers[0].y = HEIGHT / 2
            self.servers[0].x = 1000
            return
        start_y = 120
        span = 460
        step = span / (n - 1)
        for i, server in enumerate(self.servers):
            server.x = 1000
            server.y = start_y + i * step

    def _ensure_worker_count(self, target: int):
        target = max(1, min(int(target), 8))
        self.target_workers = target

        while len(self.servers) < target:
            idx = len(self.servers)
            self.servers.append(ServerWorker(node_id=f"server_{idx}", x=1000, y=HEIGHT / 2))

        while len(self.servers) > target:
            removed = False
            for i in range(len(self.servers) - 1, -1, -1):
                if self.servers[i].current_message is None:
                    self.servers.pop(i)
                    removed = True
                    break
            if not removed:
                break

        self._layout_servers()

    def _sample_service_time(self) -> float:
        # M/M/c: exponential service time with mean = processing_time (1/μ)
        return random.expovariate(1.0 / self.processing_time)

    def _record_delivery(self):
        self.delivery_times.append(self.simulation_time)
        cutoff = self.simulation_time - THROUGHPUT_WINDOW
        while self.delivery_times and self.delivery_times[0] < cutoff:
            self.delivery_times.popleft()

    def _get_throughput(self) -> float:
        if not self.delivery_times:
            return 0.0
        window = min(THROUGHPUT_WINDOW, max(self.simulation_time, 0.001))
        return len(self.delivery_times) / window

    def step(self, dt: float):
        self.simulation_time += dt
        self._ensure_worker_count(self.target_workers)

        # 1. Generate requests — P = λ · dt per client
        for c_id, c in self.clients.items():
            if random.random() < self.message_rate * dt:
                target_server = random.choice(self.servers)
                self.messages.append(Message(c.x, c.y, sender_id=c_id, target_server_id=target_server.id))
                self.total_messages += 1

        # 2. Broker distributes to free servers (FIFO)
        for s in self.servers:
            if not s.current_message:
                if self.broker_queue:
                    msg = self.broker_queue.popleft()
                    msg.state = "to_server"
                    msg.target_server_id = s.id

        # 3. Process server times — T_left = T_left - dt
        for s in self.servers:
            if s.current_message and s.current_message.state == "processing":
                s.processing_time_left -= dt
                if s.processing_time_left <= 0:
                    msg = s.current_message
                    msg.state = "to_client"
                    msg.target_client_id = msg.sender_id
                    s.current_message = None

        # 4. Update message positions
        messages_to_remove = []
        for msg in self.messages:
            if msg.state == "to_broker":
                reached = msg.move_towards(self.broker_x, self.broker_y, dt, MESSAGE_SPEED)
                if reached:
                    if len(self.broker_queue) < self.max_queue_size:
                        self.broker_queue.append(msg)
                        msg.state = "queued"
                    else:
                        self.lost_messages += 1
                        messages_to_remove.append(msg)
                        
            elif msg.state == "to_server":
                target_s = next((s for s in self.servers if s.id == msg.target_server_id), None)
                if target_s:
                    reached = msg.move_towards(target_s.x, target_s.y, dt, MESSAGE_SPEED)
                    if reached:
                        service_time = self._sample_service_time()
                        target_s.current_message = msg
                        target_s.total_processing_time = service_time
                        target_s.processing_time_left = service_time
                        msg.state = "processing"
                else:
                    if len(self.broker_queue) < self.max_queue_size:
                        self.broker_queue.append(msg)
                        msg.state = "queued"
                    else:
                        self.lost_messages += 1
                        messages_to_remove.append(msg)
                        
            elif msg.state == "to_client":
                client = self.clients.get(msg.target_client_id)
                if client:
                    reached = msg.move_towards(client.x, client.y, dt, MESSAGE_SPEED)
                    if reached:
                        self.delivered_messages += 1
                        delay = time.time() - msg.creation_time
                        self.total_delay += delay
                        self._record_delivery()
                        messages_to_remove.append(msg)
                else:
                    messages_to_remove.append(msg)
                    
        for msg in messages_to_remove:
            if msg in self.messages:
                self.messages.remove(msg)

    def get_state_snapshot(self) -> dict:
        avg_delay = 0.0
        if self.delivered_messages > 0:
            avg_delay = self.total_delay / self.delivered_messages
            
        server_nodes = [
            ServerNode(id=s.id, x=s.x, y=s.y, is_busy=(s.current_message is not None), processing_progress=s.get_progress())
            for s in self.servers
        ]
            
        snapshot = SimulationSnapshot(
            clients=list(self.clients.values()),
            servers=server_nodes,
            broker=BrokerNode(id="broker_1", x=self.broker_x, y=self.broker_y, queue_length=len(self.broker_queue)),
            messages=[MessageDTO(id=m.id, x=m.x, y=m.y, state=m.state) for m in self.messages if m.state not in ["queued", "processing"]],
            stats={
                "total_messages": self.total_messages,
                "delivered_messages": self.delivered_messages,
                "lost_messages": self.lost_messages,
                "avg_delay": avg_delay,
                "throughput": self._get_throughput(),
            },
            params={
                "message_rate": self.message_rate,
                "processing_time": self.processing_time,
                "max_queue_size": float(self.max_queue_size),
                "workers": float(self.target_workers),
            }
        )
        
        return asdict(snapshot)
