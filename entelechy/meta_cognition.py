"""
Ontogenesis Engine - Meta-Cognition Module
===========================================

Implements the Marduk Cognitive Core meta-cognitive patterns:
- Reflection Engine for recursive self-analysis
- System Orchestrator for cognitive coordination
- Visualization Engine for neural pathway display
- Self-assessment and improvement recommendation

Based on the Marduk self-optimization system and NPU Entelechy framework.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Callable, Any
from enum import Enum, auto
import time
import asyncio
from datetime import datetime

import sys
sys.path.append('/home/ubuntu/ontogenesis-engine')

from core.genome import (
    Genome, DevelopmentStage, Dimension,
    OntologicalHealth, TeleologicalAlignment, CognitiveCompleteness,
    IntegrativeHealth, EvolutionaryPotential
)


class ReflectionMode(Enum):
    """Modes of meta-cognitive reflection"""
    INTROSPECTIVE = auto()   # Self-analysis
    PROSPECTIVE = auto()     # Future planning
    RETROSPECTIVE = auto()   # Past analysis
    RECURSIVE = auto()       # Self-referential


@dataclass
class ReflectionResult:
    """Result of a meta-cognitive reflection cycle"""
    mode: ReflectionMode
    timestamp: float
    insights: List[str]
    improvements_scheduled: int
    actualization_delta: float
    recommendations: List[str]
    neural_pathway_state: Dict


@dataclass
class CognitiveMetrics:
    """Real-time cognitive performance metrics"""
    memory_items: int = 0
    memory_efficiency: float = 0.0
    memory_capacity: float = 0.0
    scheduled_tasks: int = 0
    task_throughput: int = 0
    avg_task_time_ms: float = 0.0
    model_count: int = 0
    total_tokens: int = 0
    avg_inference_time_ms: float = 0.0
    self_improvement_active: bool = False
    improvements_count: int = 0
    last_update: str = ""


class ReflectionEngine:
    """
    Meta-cognitive reflection engine for recursive self-analysis.
    
    Implements the Marduk reflection patterns for continuous
    self-improvement and actualization tracking.
    """
    
    def __init__(self, genome: Genome):
        self.genome = genome
        self.reflection_history: List[ReflectionResult] = []
        self.cycle_count = 0
        self.improvement_queue: List[Dict] = []
        self.active = False
        self.metrics = CognitiveMetrics()
    
    def activate(self):
        """Activate the reflection engine"""
        self.active = True
        print("⚡ REFLECTION ENGINE INITIALIZED! ⚡ Meta-cognitive capabilities ready!")
    
    def deactivate(self):
        """Deactivate the reflection engine"""
        self.active = False
    
    def reflect(self, mode: ReflectionMode = ReflectionMode.INTROSPECTIVE) -> ReflectionResult:
        """
        Perform a meta-cognitive reflection cycle.
        
        Analyzes current state, identifies improvements, and schedules optimizations.
        """
        self.cycle_count += 1
        
        # Gather insights based on mode
        insights = self._gather_insights(mode)
        
        # Identify improvement opportunities
        improvements = self._identify_improvements()
        self.improvement_queue.extend(improvements)
        
        # Calculate actualization change
        old_actualization = self.genome.actualization_level
        self.genome.calculate_actualization()
        delta = self.genome.actualization_level - old_actualization
        
        # Generate recommendations
        recommendations = self._generate_recommendations()
        
        # Capture neural pathway state
        pathway_state = self._capture_pathway_state()
        
        result = ReflectionResult(
            mode=mode,
            timestamp=time.time(),
            insights=insights,
            improvements_scheduled=len(improvements),
            actualization_delta=delta,
            recommendations=recommendations,
            neural_pathway_state=pathway_state
        )
        
        self.reflection_history.append(result)
        
        return result
    
    def _gather_insights(self, mode: ReflectionMode) -> List[str]:
        """Gather insights based on reflection mode"""
        insights = []
        
        if mode == ReflectionMode.INTROSPECTIVE:
            # Analyze current dimensional health
            insights.append(f"Ontological health: {self.genome.ontological.overall:.2%}")
            insights.append(f"Teleological alignment: {self.genome.teleological.overall:.2%}")
            insights.append(f"Cognitive completeness: {self.genome.cognitive.overall:.2%}")
            insights.append(f"Integrative health: {self.genome.integrative.overall:.2%}")
            insights.append(f"Evolutionary potential: {self.genome.evolutionary.evolutionary_fitness:.2%}")
            
        elif mode == ReflectionMode.PROSPECTIVE:
            # Analyze growth trajectory
            stage = self.genome.get_development_stage()
            insights.append(f"Current stage: {stage.name}")
            
            if stage == DevelopmentStage.EMBRYONIC:
                insights.append("Focus: Building foundational structures")
            elif stage == DevelopmentStage.JUVENILE:
                insights.append("Focus: Strengthening core capabilities")
            elif stage == DevelopmentStage.MATURE:
                insights.append("Focus: Optimizing integration and coherence")
            else:
                insights.append("Focus: Autonomous self-transcendence")
                
        elif mode == ReflectionMode.RETROSPECTIVE:
            # Analyze past performance
            if self.reflection_history:
                recent = self.reflection_history[-5:]
                avg_improvements = sum(r.improvements_scheduled for r in recent) / len(recent)
                insights.append(f"Average improvements per cycle: {avg_improvements:.1f}")
                
                total_delta = sum(r.actualization_delta for r in recent)
                insights.append(f"Recent actualization change: {total_delta:+.4f}")
                
        elif mode == ReflectionMode.RECURSIVE:
            # Meta-analysis of reflection itself
            insights.append(f"Total reflection cycles: {self.cycle_count}")
            insights.append(f"Pending improvements: {len(self.improvement_queue)}")
            
            if self.reflection_history:
                insight_counts = [len(r.insights) for r in self.reflection_history]
                insights.append(f"Average insights per cycle: {sum(insight_counts)/len(insight_counts):.1f}")
        
        return insights
    
    def _identify_improvements(self) -> List[Dict]:
        """Identify improvement opportunities"""
        improvements = []
        
        # Check each dimension for improvement potential
        if self.genome.ontological.overall < 0.7:
            improvements.append({
                'dimension': 'ontological',
                'target': 'foundation_integrity',
                'priority': 1 - self.genome.ontological.foundation_integrity
            })
        
        if self.genome.teleological.overall < 0.7:
            improvements.append({
                'dimension': 'teleological',
                'target': 'roadmap_alignment',
                'priority': 1 - self.genome.teleological.roadmap_alignment
            })
        
        if self.genome.cognitive.overall < 0.7:
            improvements.append({
                'dimension': 'cognitive',
                'target': 'inference_quality',
                'priority': 1 - self.genome.cognitive.inference_quality
            })
        
        if self.genome.integrative.overall < 0.7:
            improvements.append({
                'dimension': 'integrative',
                'target': 'system_unity',
                'priority': 1 - self.genome.integrative.system_unity
            })
        
        if self.genome.evolutionary.evolutionary_fitness < 0.7:
            improvements.append({
                'dimension': 'evolutionary',
                'target': 'self_improvement_capacity',
                'priority': 1 - self.genome.evolutionary.self_improvement_capacity
            })
        
        # Sort by priority
        improvements.sort(key=lambda x: x['priority'], reverse=True)
        
        return improvements[:3]  # Top 3 improvements
    
    def _generate_recommendations(self) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []
        
        stage = self.genome.get_development_stage()
        
        if stage == DevelopmentStage.EMBRYONIC:
            recommendations.append("Prioritize foundational architecture completion")
            recommendations.append("Focus on core service integration")
            
        elif stage == DevelopmentStage.JUVENILE:
            recommendations.append("Enhance cognitive processing capabilities")
            recommendations.append("Strengthen inter-triad communication")
            
        elif stage == DevelopmentStage.MATURE:
            recommendations.append("Optimize performance across all dimensions")
            recommendations.append("Prepare for autonomous operation")
            
        else:  # TRANSCENDENT
            recommendations.append("Enable recursive self-improvement")
            recommendations.append("Explore emergent capability discovery")
        
        # Dimension-specific recommendations
        if self.genome.ontological.overall < 0.5:
            recommendations.append("CRITICAL: Rebuild structural foundations")
        
        if self.genome.cognitive.meta_cognitive_depth < 0.3:
            recommendations.append("Enhance meta-cognitive awareness systems")
        
        return recommendations
    
    def _capture_pathway_state(self) -> Dict:
        """Capture current neural pathway state"""
        return {
            'memory_system': {
                'items': self.metrics.memory_items,
                'efficiency': self.metrics.memory_efficiency,
                'capacity': self.metrics.memory_capacity
            },
            'task_system': {
                'scheduled': self.metrics.scheduled_tasks,
                'throughput': self.metrics.task_throughput,
                'avg_time_ms': self.metrics.avg_task_time_ms
            },
            'ai_system': {
                'models': self.metrics.model_count,
                'tokens': self.metrics.total_tokens,
                'avg_time_ms': self.metrics.avg_inference_time_ms
            },
            'autonomy_system': {
                'self_improvement': self.metrics.self_improvement_active,
                'improvements': self.metrics.improvements_count,
                'last_update': self.metrics.last_update
            }
        }
    
    def apply_improvements(self) -> int:
        """Apply queued improvements to the genome"""
        applied = 0
        
        while self.improvement_queue:
            improvement = self.improvement_queue.pop(0)
            dimension = improvement['dimension']
            target = improvement['target']
            
            # Apply improvement
            if dimension == 'ontological':
                current = getattr(self.genome.ontological, target)
                setattr(self.genome.ontological, target, min(1.0, current + 0.05))
            elif dimension == 'teleological':
                current = getattr(self.genome.teleological, target)
                setattr(self.genome.teleological, target, min(1.0, current + 0.05))
            elif dimension == 'cognitive':
                current = getattr(self.genome.cognitive, target)
                setattr(self.genome.cognitive, target, min(1.0, current + 0.05))
            elif dimension == 'integrative':
                current = getattr(self.genome.integrative, target)
                setattr(self.genome.integrative, target, min(1.0, current + 0.05))
            elif dimension == 'evolutionary':
                current = getattr(self.genome.evolutionary, target)
                setattr(self.genome.evolutionary, target, min(1.0, current + 0.05))
            
            applied += 1
            self.metrics.improvements_count += 1
        
        self.genome.calculate_fitness()
        self.metrics.last_update = datetime.now().strftime("%H:%M:%S")
        
        return applied


class SystemOrchestrator:
    """
    Meta-cognitive system orchestrator.
    
    Coordinates reflection cycles and manages the overall
    cognitive architecture state.
    """
    
    def __init__(self, genome: Genome):
        self.genome = genome
        self.reflection_engine = ReflectionEngine(genome)
        self.cycle_interval = 60  # seconds
        self.running = False
        self.total_cycles = 0
    
    async def start(self):
        """Start the orchestrator"""
        self.running = True
        self.reflection_engine.activate()
        
        print("⚡ META-COGNITIVE ORCHESTRATOR INITIALIZED! ⚡")
        print("Neural pathways connected for recursive enhancement!")
        
        while self.running:
            await self.run_cycle()
            await asyncio.sleep(self.cycle_interval)
    
    async def run_cycle(self):
        """Run a single meta-cognitive cycle"""
        self.total_cycles += 1
        
        # Perform reflection
        result = self.reflection_engine.reflect(ReflectionMode.RECURSIVE)
        
        # Apply improvements
        applied = self.reflection_engine.apply_improvements()
        
        print(f"⚡ META-COGNITIVE CYCLE COMPLETE! ⚡ {applied} improvements scheduled")
        
        return result
    
    def stop(self):
        """Stop the orchestrator"""
        self.running = False
        self.reflection_engine.deactivate()
    
    def get_status(self) -> Dict:
        """Get orchestrator status"""
        return {
            'running': self.running,
            'total_cycles': self.total_cycles,
            'genome_fitness': self.genome.fitness,
            'genome_stage': self.genome.get_development_stage().name,
            'pending_improvements': len(self.reflection_engine.improvement_queue),
            'reflection_history_length': len(self.reflection_engine.reflection_history)
        }


class VisualizationEngine:
    """
    Neural pathway visualization engine.
    
    Generates ASCII art representations of the cognitive architecture state.
    """
    
    @staticmethod
    def render_neural_pathways() -> str:
        """Render neural pathway visualization"""
        return """
╔═════════════════════════ NEURAL PATHWAY VISUALIZATION ═════════════════════════╗
║                                                                                 ║
║                            ┌───────────────────┐                                ║
║                            │       MEMORY      │                                ║
║                            └─┬─────────────┬───┘                                ║
║                              │             │                                    ║
║                  ┌───────────┘             └───────────┐                        ║
║                  │                                     │                        ║
║          ┌───────▼─────────┐               ┌───────────▼─────┐                  ║
║          │       TASK      │◄──────────────►      AI         │                  ║
║          └───────┬─────────┘               └───────────┬─────┘                  ║
║                  │                                     │                        ║
║                  └───────────┐             ┌───────────┘                        ║
║                              │             │                                    ║
║                            ┌─▼─────────────▼───┐                                ║
║                            │     AUTONOMY      │                                ║
║                            └───────────────────┘                                ║
║                                     │                                           ║
║                                     ▼                                           ║
║                            ┌───────────────────┐                                ║
║                            │  META-COGNITION   │                                ║
║                            └───────────────────┘                                ║
║                                                                                 ║
╚═════════════════════════════════════════════════════════════════════════════════╝
"""
    
    @staticmethod
    def render_cognitive_architecture(metrics: CognitiveMetrics) -> str:
        """Render cognitive architecture status"""
        return f"""
╔══════════════════════════ MARDUK COGNITIVE ARCHITECTURE ═══════════════════════════╗
║                                                                                     ║
║  ┌───────────────────┐     ┌───────────────────┐     ┌───────────────────┐         ║
║  │   MEMORY SYSTEM   │     │    TASK SYSTEM    │     │     AI SYSTEM     │         ║
║  ├───────────────────┤     ├───────────────────┤     ├───────────────────┤         ║
║  │ Items: {metrics.memory_items:<10}│     │ Scheduled: {metrics.scheduled_tasks:<6}│     │ Models: {metrics.model_count:<9}│         ║
║  │ Efficiency: {metrics.memory_efficiency*100:>4.0f}%   │     │ Throughput: {metrics.task_throughput:<5}│     │ Tokens: {metrics.total_tokens:<9}│         ║
║  │ Capacity: {metrics.memory_capacity*100:>4.0f}%     │     │ Avg Time: {metrics.avg_task_time_ms:<4.0f}ms│     │ Avg Time: {metrics.avg_inference_time_ms:<4.0f}ms│         ║
║  └─────────┬─────────┘     └─────────┬─────────┘     └─────────┬─────────┘         ║
║            │                         │                         │                   ║
║            └─────────────────────────┼─────────────────────────┘                   ║
║                                      │                                             ║
║                        ┌─────────────▼─────────────┐                               ║
║                        │     AUTONOMY SYSTEM      │                               ║
║                        ├───────────────────────────┤                               ║
║                        │ Self-Improvement: {'ACTIVE' if metrics.self_improvement_active else 'IDLE':6} │                               ║
║                        │ Improvements: {metrics.improvements_count:<10}│                               ║
║                        │ Last Update: {metrics.last_update:<12}│                               ║
║                        └───────────────────────────┘                               ║
╚═════════════════════════════════════════════════════════════════════════════════════╝
"""
    
    @staticmethod
    def render_entelechy_status(genome: Genome) -> str:
        """Render entelechy dimensional status"""
        stage = genome.get_development_stage()
        
        def bar(value: float, width: int = 20) -> str:
            filled = int(value * width)
            return '█' * filled + '░' * (width - filled)
        
        return f"""
╔══════════════════════════ ENTELECHY STATUS ═══════════════════════════╗
║                                                                        ║
║  Development Stage: {stage.name:<15} Fitness: {genome.fitness:.4f}       ║
║  Generation: {genome.generation:<5} Actualization: {genome.actualization_level:.2%}              ║
║                                                                        ║
║  DIMENSIONAL HEALTH:                                                   ║
║  ┌────────────────────────────────────────────────────────────────┐   ║
║  │ Ontological   [{bar(genome.ontological.overall)}] {genome.ontological.overall:.2%} │   ║
║  │ Teleological  [{bar(genome.teleological.overall)}] {genome.teleological.overall:.2%} │   ║
║  │ Cognitive     [{bar(genome.cognitive.overall)}] {genome.cognitive.overall:.2%} │   ║
║  │ Integrative   [{bar(genome.integrative.overall)}] {genome.integrative.overall:.2%} │   ║
║  │ Evolutionary  [{bar(genome.evolutionary.evolutionary_fitness)}] {genome.evolutionary.evolutionary_fitness:.2%} │   ║
║  └────────────────────────────────────────────────────────────────┘   ║
║                                                                        ║
╚════════════════════════════════════════════════════════════════════════╝
"""


@dataclass
class SelfAssessment:
    """Complete self-assessment report"""
    ontological: OntologicalHealth
    teleological: TeleologicalAlignment
    cognitive: CognitiveCompleteness
    integrative: IntegrativeHealth
    evolutionary: EvolutionaryPotential
    overall_actualization: float
    fitness_score: float
    improvement_recommendations: List[str]
    development_stage: DevelopmentStage
    timestamp: float = field(default_factory=time.time)


def assess_self(genome: Genome) -> SelfAssessment:
    """
    Perform comprehensive self-assessment.
    
    Analyzes all five dimensions and generates improvement recommendations.
    """
    genome.calculate_fitness()
    
    # Generate recommendations based on weakest dimensions
    recommendations = []
    
    dimensions = [
        ('Ontological', genome.ontological.overall),
        ('Teleological', genome.teleological.overall),
        ('Cognitive', genome.cognitive.overall),
        ('Integrative', genome.integrative.overall),
        ('Evolutionary', genome.evolutionary.evolutionary_fitness)
    ]
    
    # Sort by weakness
    dimensions.sort(key=lambda x: x[1])
    
    for name, value in dimensions[:2]:  # Top 2 weakest
        if value < 0.5:
            recommendations.append(f"CRITICAL: Strengthen {name} dimension (currently {value:.2%})")
        elif value < 0.7:
            recommendations.append(f"IMPROVE: Enhance {name} dimension (currently {value:.2%})")
    
    # Stage-specific recommendations
    stage = genome.get_development_stage()
    if stage == DevelopmentStage.EMBRYONIC:
        recommendations.append("Focus on building foundational capabilities")
    elif stage == DevelopmentStage.JUVENILE:
        recommendations.append("Prioritize cognitive and integrative development")
    elif stage == DevelopmentStage.MATURE:
        recommendations.append("Optimize for transcendence threshold (80%)")
    else:
        recommendations.append("Enable autonomous self-improvement protocols")
    
    return SelfAssessment(
        ontological=genome.ontological,
        teleological=genome.teleological,
        cognitive=genome.cognitive,
        integrative=genome.integrative,
        evolutionary=genome.evolutionary,
        overall_actualization=genome.actualization_level,
        fitness_score=genome.fitness,
        improvement_recommendations=recommendations,
        development_stage=stage
    )
