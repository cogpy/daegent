"""
Ontogenesis Engine - Triadic Architecture Module
=================================================

Implements the Cosmos System 5 neurological ennead architecture:
- 3 Triads (Cerebral, Somatic, Autonomic)
- 18 Services following [[D-T]-[P-O]-[S-M]] pattern
- 3 Polarities (Sympathetic, Parasympathetic, Somatic)

The Cognitive Triad C-S-A [3-6-9] creates a Potential-Commitment-Performance
topology governing cognitive and behavioral processes.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Callable, Any
from enum import Enum, auto
from abc import ABC, abstractmethod
import asyncio
import time
import uuid


class TriadType(Enum):
    """The three triads of the neurological ennead"""
    CEREBRAL = auto()   # Yellow - Neocortex Executive Functions
    SOMATIC = auto()    # Light Blue - Basal System Motor Control
    AUTONOMIC = auto()  # Turquoise - Autonomic Nervous System


class ServicePosition(Enum):
    """Service positions in the [[D-T]-[P-O]-[S-M]] pattern"""
    # Development-Treasury (Potential dimension, positions 2-7)
    D_DEVELOPMENT = 2   # PD - Processing Director
    T_TREASURY = 7      # T - Thought/Trigger
    
    # Production-Organization (Commitment dimension, positions 5-4)
    P_PRODUCTION = 5    # P - Processing
    O_ORGANIZATION = 4  # O - Output
    
    # Sales-Market (Performance dimension, positions 8-1)
    S_SALES = 8         # S - Sensory/State
    M_MARKET = 1        # M - Motor/Monitoring


class Polarity(Enum):
    """Three-polarity system governing communication patterns"""
    SYMPATHETIC = "sympathetic"       # Event-driven, fight-or-flight
    PARASYMPATHETIC = "parasympathetic"  # Background, rest-and-digest
    SOMATIC = "somatic"               # Behavioral, voluntary control


@dataclass
class ServiceConfig:
    """Configuration for a cognitive service"""
    name: str
    position: ServicePosition
    port: int
    polarity: Polarity
    neurological_mapping: str
    function: str
    triad: TriadType


@dataclass
class Message:
    """Inter-service message structure"""
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    type: str = ""
    source: str = ""
    target: str = ""
    payload: Dict = field(default_factory=dict)
    timestamp: float = field(default_factory=time.time)
    priority: int = 0


class CognitiveService(ABC):
    """
    Base class for all cognitive services in the triadic architecture.
    
    Each service implements a specific neurological function mapped from
    the human nervous system to software components.
    """
    
    def __init__(self, config: ServiceConfig):
        self.config = config
        self.id = f"{config.triad.name.lower()}-{config.name}"
        self.status = "idle"
        self.message_queue: asyncio.Queue = asyncio.Queue()
        self.handlers: Dict[str, Callable] = {}
        self.telemetry = {
            'messages_processed': 0,
            'avg_latency_ms': 0.0,
            'errors': 0,
            'last_active': time.time()
        }
    
    @abstractmethod
    async def process(self, message: Message) -> Optional[Message]:
        """Process an incoming message"""
        pass
    
    async def send(self, message: Message):
        """Send a message to another service"""
        await self.message_queue.put(message)
    
    async def receive(self) -> Message:
        """Receive a message from the queue"""
        return await self.message_queue.get()
    
    def register_handler(self, message_type: str, handler: Callable):
        """Register a handler for a specific message type"""
        self.handlers[message_type] = handler
    
    def get_status(self) -> Dict:
        """Get service status"""
        return {
            'id': self.id,
            'name': self.config.name,
            'triad': self.config.triad.name,
            'polarity': self.config.polarity.value,
            'status': self.status,
            'telemetry': self.telemetry
        }


# =============================================================================
# CEREBRAL TRIAD - Neocortex Executive Functions
# =============================================================================

class ThoughtService(CognitiveService):
    """
    T-7: Thought Service (Sympathetic Polarity)
    
    Neurological Mapping: Right Hemisphere
    Function: Intuitive idea generation, pattern recognition, creative potential
    """
    
    def __init__(self):
        super().__init__(ServiceConfig(
            name="thought",
            position=ServicePosition.T_TREASURY,
            port=3001,
            polarity=Polarity.SYMPATHETIC,
            neurological_mapping="Right Hemisphere",
            function="Intuitive idea generation, pattern recognition",
            triad=TriadType.CEREBRAL
        ))
        self.knowledge_base: Dict[str, List[str]] = {
            'technology': ['AI', 'IoT', 'blockchain', 'machine_learning', 'neural_networks'],
            'cognition': ['perception', 'memory', 'reasoning', 'learning', 'consciousness'],
            'systems': ['distributed', 'microservices', 'event-driven', 'reactive']
        }
        self.association_graph: Dict[str, List[str]] = {}
    
    async def process(self, message: Message) -> Optional[Message]:
        """Generate thoughts based on input context"""
        start_time = time.time()
        
        if message.type == "GENERATE_THOUGHTS":
            context = message.payload.get('context', '')
            complexity = message.payload.get('complexity', 'medium')
            
            thoughts = self._generate_ideas(context, complexity)
            
            response = Message(
                type="THOUGHTS_GENERATED",
                source=self.id,
                target=message.source,
                payload={
                    'thoughts': thoughts,
                    'confidence': self._calculate_confidence(thoughts),
                    'associations': self._find_associations(context)
                }
            )
            
            self.telemetry['messages_processed'] += 1
            self.telemetry['avg_latency_ms'] = (time.time() - start_time) * 1000
            self.telemetry['last_active'] = time.time()
            
            return response
        
        return None
    
    def _generate_ideas(self, context: str, complexity: str) -> List[Dict]:
        """Generate ideas based on context and complexity"""
        ideas = []
        num_ideas = {'low': 2, 'medium': 4, 'high': 8}.get(complexity, 4)
        
        for domain, concepts in self.knowledge_base.items():
            if any(c.lower() in context.lower() for c in concepts):
                ideas.append({
                    'domain': domain,
                    'concept': concepts[0],
                    'insight': f"Pattern detected in {domain} domain",
                    'potential': 0.7
                })
        
        return ideas[:num_ideas]
    
    def _calculate_confidence(self, thoughts: List[Dict]) -> float:
        """Calculate confidence score for generated thoughts"""
        if not thoughts:
            return 0.0
        return sum(t.get('potential', 0.5) for t in thoughts) / len(thoughts)
    
    def _find_associations(self, context: str) -> List[str]:
        """Find associations for the given context"""
        associations = []
        for domain, concepts in self.knowledge_base.items():
            for concept in concepts:
                if concept.lower() in context.lower():
                    associations.extend(self.knowledge_base.get(domain, []))
        return list(set(associations))[:5]


class ProcessingDirector(CognitiveService):
    """
    PD-2: Processing Director (Parasympathetic Polarity)
    
    Neurological Mapping: Central Coordination
    Function: Executive control, information flow orchestration
    """
    
    def __init__(self):
        super().__init__(ServiceConfig(
            name="processing_director",
            position=ServicePosition.D_DEVELOPMENT,
            port=3002,
            polarity=Polarity.PARASYMPATHETIC,
            neurological_mapping="Central Coordination",
            function="Executive control, information flow orchestration",
            triad=TriadType.CEREBRAL
        ))
        self.active_workflows: Dict[str, Dict] = {}
        self.resource_allocation: Dict[str, float] = {}
    
    async def process(self, message: Message) -> Optional[Message]:
        """Orchestrate processing workflows"""
        if message.type == "ORCHESTRATE":
            workflow_id = str(uuid.uuid4())[:8]
            self.active_workflows[workflow_id] = {
                'status': 'active',
                'started': time.time(),
                'tasks': message.payload.get('tasks', [])
            }
            
            return Message(
                type="WORKFLOW_STARTED",
                source=self.id,
                target=message.source,
                payload={'workflow_id': workflow_id}
            )
        
        return None


class ProcessingService(CognitiveService):
    """
    P-5: Processing Service (Somatic Polarity)
    
    Neurological Mapping: Analytical Processing
    Function: Complex reasoning, detailed analysis
    """
    
    def __init__(self, triad: TriadType = TriadType.CEREBRAL):
        port_map = {
            TriadType.CEREBRAL: 3003,
            TriadType.SOMATIC: 3013,
            TriadType.AUTONOMIC: 3024
        }
        function_map = {
            TriadType.CEREBRAL: "Complex reasoning, detailed analysis",
            TriadType.SOMATIC: "Technique implementation, motor command processing",
            TriadType.AUTONOMIC: "Emotional processing, intuitive pattern recognition"
        }
        
        super().__init__(ServiceConfig(
            name="processing",
            position=ServicePosition.P_PRODUCTION,
            port=port_map[triad],
            polarity=Polarity.SOMATIC,
            neurological_mapping="Analytical Processing",
            function=function_map[triad],
            triad=triad
        ))
    
    async def process(self, message: Message) -> Optional[Message]:
        """Perform analytical processing"""
        if message.type == "ANALYZE":
            data = message.payload.get('data', {})
            analysis = self._perform_analysis(data)
            
            return Message(
                type="ANALYSIS_COMPLETE",
                source=self.id,
                target=message.source,
                payload={'analysis': analysis}
            )
        
        return None
    
    def _perform_analysis(self, data: Dict) -> Dict:
        """Perform detailed analysis on input data"""
        return {
            'complexity': len(str(data)),
            'patterns_detected': [],
            'recommendations': [],
            'confidence': 0.75
        }


class OutputService(CognitiveService):
    """
    O-4: Output Service (Somatic Polarity)
    
    Neurological Mapping: Left Hemisphere
    Function: Logical structuring, applied techniques, formatted output
    """
    
    def __init__(self, triad: TriadType = TriadType.CEREBRAL):
        port_map = {
            TriadType.CEREBRAL: 3004,
            TriadType.SOMATIC: 3014
        }
        
        super().__init__(ServiceConfig(
            name="output",
            position=ServicePosition.O_ORGANIZATION,
            port=port_map.get(triad, 3004),
            polarity=Polarity.SOMATIC,
            neurological_mapping="Left Hemisphere",
            function="Logical structuring, formatted output",
            triad=triad
        ))
    
    async def process(self, message: Message) -> Optional[Message]:
        """Format and structure output"""
        if message.type == "FORMAT_OUTPUT":
            content = message.payload.get('content', '')
            formatted = self._format_output(content)
            
            return Message(
                type="OUTPUT_READY",
                source=self.id,
                target=message.source,
                payload={'formatted': formatted}
            )
        
        return None
    
    def _format_output(self, content: Any) -> str:
        """Format content for output"""
        return str(content)


# =============================================================================
# SOMATIC TRIAD - Basal System Motor Control
# =============================================================================

class MotorControlService(CognitiveService):
    """
    M-1: Motor Control Service (Sympathetic Polarity)
    
    Neurological Mapping: Basal System
    Function: Action coordination, behavioral sequence management
    """
    
    def __init__(self):
        super().__init__(ServiceConfig(
            name="motor_control",
            position=ServicePosition.M_MARKET,
            port=3011,
            polarity=Polarity.SYMPATHETIC,
            neurological_mapping="Basal System",
            function="Action coordination, behavioral sequence management",
            triad=TriadType.SOMATIC
        ))
        self.action_queue: List[Dict] = []
        self.current_action: Optional[Dict] = None
    
    async def process(self, message: Message) -> Optional[Message]:
        """Coordinate motor actions"""
        if message.type == "EXECUTE_ACTION":
            action = message.payload.get('action', {})
            self.action_queue.append(action)
            
            return Message(
                type="ACTION_QUEUED",
                source=self.id,
                target=message.source,
                payload={'queue_position': len(self.action_queue)}
            )
        
        return None


class SensoryService(CognitiveService):
    """
    S-8: Sensory Service (Somatic Polarity)
    
    Neurological Mapping: Sensory Systems
    Function: Environmental input processing, perception
    """
    
    def __init__(self):
        super().__init__(ServiceConfig(
            name="sensory",
            position=ServicePosition.S_SALES,
            port=3012,
            polarity=Polarity.SOMATIC,
            neurological_mapping="Sensory Systems",
            function="Environmental input processing, perception",
            triad=TriadType.SOMATIC
        ))
        self.sensory_buffer: List[Dict] = []
    
    async def process(self, message: Message) -> Optional[Message]:
        """Process sensory input"""
        if message.type == "SENSE_INPUT":
            input_data = message.payload.get('input', {})
            perception = self._process_perception(input_data)
            
            return Message(
                type="PERCEPTION_READY",
                source=self.id,
                target=message.source,
                payload={'perception': perception}
            )
        
        return None
    
    def _process_perception(self, input_data: Dict) -> Dict:
        """Process raw input into perception"""
        return {
            'type': input_data.get('type', 'unknown'),
            'salience': 0.5,
            'features': [],
            'timestamp': time.time()
        }


# =============================================================================
# AUTONOMIC TRIAD - Autonomic Nervous System
# =============================================================================

class MonitoringService(CognitiveService):
    """
    M-1: Monitoring Service (Parasympathetic Polarity)
    
    Neurological Mapping: Autonomic Monitoring
    Function: Continuous health monitoring, performance metrics
    """
    
    def __init__(self):
        super().__init__(ServiceConfig(
            name="monitoring",
            position=ServicePosition.M_MARKET,
            port=3021,
            polarity=Polarity.PARASYMPATHETIC,
            neurological_mapping="Autonomic Monitoring",
            function="Continuous health monitoring, performance metrics",
            triad=TriadType.AUTONOMIC
        ))
        self.metrics: Dict[str, List[float]] = {}
        self.alerts: List[Dict] = []
    
    async def process(self, message: Message) -> Optional[Message]:
        """Monitor system health"""
        if message.type == "HEALTH_CHECK":
            health = self._assess_health()
            
            return Message(
                type="HEALTH_REPORT",
                source=self.id,
                target=message.source,
                payload={'health': health}
            )
        
        return None
    
    def _assess_health(self) -> Dict:
        """Assess overall system health"""
        return {
            'status': 'healthy',
            'uptime': time.time(),
            'metrics': self.metrics,
            'alerts': self.alerts
        }


class StateManagementService(CognitiveService):
    """
    S-8: State Management Service (Parasympathetic Polarity)
    
    Neurological Mapping: Limbic System
    Function: System state maintenance, emotional context
    """
    
    def __init__(self):
        super().__init__(ServiceConfig(
            name="state_management",
            position=ServicePosition.S_SALES,
            port=3022,
            polarity=Polarity.PARASYMPATHETIC,
            neurological_mapping="Limbic System",
            function="System state maintenance, emotional context",
            triad=TriadType.AUTONOMIC
        ))
        self.state: Dict = {}
        self.emotional_context: Dict = {'valence': 0.0, 'arousal': 0.0}
    
    async def process(self, message: Message) -> Optional[Message]:
        """Manage system state"""
        if message.type == "GET_STATE":
            return Message(
                type="STATE_REPORT",
                source=self.id,
                target=message.source,
                payload={'state': self.state, 'emotional_context': self.emotional_context}
            )
        elif message.type == "SET_STATE":
            self.state.update(message.payload.get('state', {}))
            return Message(
                type="STATE_UPDATED",
                source=self.id,
                target=message.source,
                payload={'success': True}
            )
        
        return None


class TriggerService(CognitiveService):
    """
    T-7: Trigger Service (Sympathetic Polarity)
    
    Neurological Mapping: Autonomic Responses
    Function: Reflexive reactions, emergency procedures
    """
    
    def __init__(self):
        super().__init__(ServiceConfig(
            name="trigger",
            position=ServicePosition.T_TREASURY,
            port=3025,
            polarity=Polarity.SYMPATHETIC,
            neurological_mapping="Autonomic Responses",
            function="Reflexive reactions, emergency procedures",
            triad=TriadType.AUTONOMIC
        ))
        self.triggers: Dict[str, Callable] = {}
        self.active_triggers: List[str] = []
    
    async def process(self, message: Message) -> Optional[Message]:
        """Handle trigger events"""
        if message.type == "TRIGGER_EVENT":
            event = message.payload.get('event', '')
            if event in self.triggers:
                self.triggers[event]()
                self.active_triggers.append(event)
            
            return Message(
                type="TRIGGER_ACTIVATED",
                source=self.id,
                target=message.source,
                payload={'event': event, 'activated': event in self.triggers}
            )
        
        return None


# =============================================================================
# TRIAD ORCHESTRATOR
# =============================================================================

class TriadOrchestrator:
    """
    Orchestrates the three triads of the cognitive architecture.
    
    Manages the 18-service topology and coordinates communication
    across the Cerebral, Somatic, and Autonomic triads.
    """
    
    def __init__(self):
        # Initialize all services
        self.services: Dict[str, CognitiveService] = {}
        
        # Cerebral Triad
        self.services['cerebral-thought'] = ThoughtService()
        self.services['cerebral-processing_director'] = ProcessingDirector()
        self.services['cerebral-processing'] = ProcessingService(TriadType.CEREBRAL)
        self.services['cerebral-output'] = OutputService(TriadType.CEREBRAL)
        
        # Somatic Triad
        self.services['somatic-motor_control'] = MotorControlService()
        self.services['somatic-sensory'] = SensoryService()
        self.services['somatic-processing'] = ProcessingService(TriadType.SOMATIC)
        self.services['somatic-output'] = OutputService(TriadType.SOMATIC)
        
        # Autonomic Triad
        self.services['autonomic-monitoring'] = MonitoringService()
        self.services['autonomic-state_management'] = StateManagementService()
        self.services['autonomic-processing'] = ProcessingService(TriadType.AUTONOMIC)
        self.services['autonomic-trigger'] = TriggerService()
        
        self.event_bus: asyncio.Queue = asyncio.Queue()
        self.running = False
    
    async def route_message(self, message: Message):
        """Route a message to the appropriate service"""
        if message.target in self.services:
            response = await self.services[message.target].process(message)
            if response:
                await self.event_bus.put(response)
    
    async def broadcast(self, message: Message, polarity: Optional[Polarity] = None):
        """Broadcast a message to services of a specific polarity"""
        for service in self.services.values():
            if polarity is None or service.config.polarity == polarity:
                await service.send(message)
    
    def get_triad_status(self, triad: TriadType) -> Dict:
        """Get status of all services in a triad"""
        return {
            name: service.get_status()
            for name, service in self.services.items()
            if service.config.triad == triad
        }
    
    def get_full_status(self) -> Dict:
        """Get status of all services"""
        return {
            'cerebral': self.get_triad_status(TriadType.CEREBRAL),
            'somatic': self.get_triad_status(TriadType.SOMATIC),
            'autonomic': self.get_triad_status(TriadType.AUTONOMIC),
            'total_services': len(self.services),
            'running': self.running
        }
    
    async def start(self):
        """Start the orchestrator"""
        self.running = True
        print("╔═══════════════════════════════════════════════════════════════╗")
        print("║           TRIADIC ARCHITECTURE INITIALIZED                     ║")
        print("╠═══════════════════════════════════════════════════════════════╣")
        print(f"║  Cerebral Triad:  {len(self.get_triad_status(TriadType.CEREBRAL))} services                              ║")
        print(f"║  Somatic Triad:   {len(self.get_triad_status(TriadType.SOMATIC))} services                              ║")
        print(f"║  Autonomic Triad: {len(self.get_triad_status(TriadType.AUTONOMIC))} services                              ║")
        print("╚═══════════════════════════════════════════════════════════════╝")
    
    async def stop(self):
        """Stop the orchestrator"""
        self.running = False
