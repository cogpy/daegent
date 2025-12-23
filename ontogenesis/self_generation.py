"""
Ontogenesis Engine - Self-Generation Module
============================================

Implements ontogenetic self-generation capabilities:
- Self-replication with genetic mutation
- Sexual reproduction with crossover
- Population-based evolution
- Self-optimization through iterative improvement
- Self-repair and transcendence

Based on the NPU Ontogenesis framework.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Callable, Tuple
from enum import Enum, auto
import random
import math
import time
import copy

import sys
sys.path.append('/home/ubuntu/ontogenesis-engine')

from core.genome import (
    Genome, GenomeFactory, GeneticTraits, DevelopmentStage,
    OntologicalHealth, TeleologicalAlignment, CognitiveCompleteness,
    IntegrativeHealth, EvolutionaryPotential, Dimension
)


@dataclass
class EvolutionConfig:
    """Configuration for evolutionary optimization"""
    population_size: int = 20
    mutation_rate: float = 0.15
    crossover_rate: float = 0.8
    elitism_rate: float = 0.1
    max_generations: int = 100
    fitness_threshold: float = 0.9
    tournament_size: int = 3
    stagnation_limit: int = 10


@dataclass
class GenerationStats:
    """Statistics for a single generation"""
    generation: int
    best_fitness: float
    avg_fitness: float
    worst_fitness: float
    diversity: float
    improvements: int
    stagnation_count: int


class SelectionMethod(Enum):
    """Selection methods for evolution"""
    TOURNAMENT = auto()
    ROULETTE = auto()
    RANK = auto()
    ELITIST = auto()


class OntogenesisEngine:
    """
    The core ontogenesis engine for self-generating systems.
    
    Implements:
    - Self-generation (asexual reproduction)
    - Self-reproduction (sexual reproduction)
    - Self-optimization (iterative improvement)
    - Self-repair (weakness identification and correction)
    - Self-transcendence (autonomous evolution)
    """
    
    def __init__(self, config: Optional[EvolutionConfig] = None):
        self.config = config or EvolutionConfig()
        self.population: List[Genome] = []
        self.history: List[GenerationStats] = []
        self.best_genome: Optional[Genome] = None
        self.generation = 0
        self.stagnation_count = 0
        self.callbacks: Dict[str, List[Callable]] = {
            'on_generation': [],
            'on_improvement': [],
            'on_transcendence': []
        }
    
    def initialize_population(self, seed_genome: Optional[Genome] = None) -> List[Genome]:
        """Initialize the population from a seed genome or create new"""
        if seed_genome:
            # Create population through mutation from seed
            self.population = [seed_genome]
            for _ in range(self.config.population_size - 1):
                offspring = seed_genome.replicate(self.config.mutation_rate)
                self._randomize_assessments(offspring)
                offspring.calculate_fitness()
                self.population.append(offspring)
        else:
            # Create entirely new population
            self.population = [
                GenomeFactory.create_primordial()
                for _ in range(self.config.population_size)
            ]
            for genome in self.population:
                self._randomize_assessments(genome)
                genome.calculate_fitness()
        
        self._update_best()
        return self.population
    
    def _randomize_assessments(self, genome: Genome):
        """Randomize dimensional assessments for diversity"""
        genome.ontological = OntologicalHealth(
            foundation_integrity=random.uniform(0.3, 0.8),
            core_completeness=random.uniform(0.2, 0.7),
            specialized_features=random.uniform(0.1, 0.5),
            architectural_coherence=random.uniform(0.3, 0.7)
        )
        genome.teleological = TeleologicalAlignment(
            phase_completion=[random.uniform(0.5, 1.0) - i*0.15 for i in range(5)],
            roadmap_alignment=random.uniform(0.4, 0.8),
            actualization_trajectory=random.uniform(0.3, 0.7),
            purpose_clarity=random.uniform(0.5, 0.9)
        )
        genome.cognitive = CognitiveCompleteness(
            inference_quality=random.uniform(0.3, 0.7),
            performance_intelligence=random.uniform(0.2, 0.6),
            meta_cognitive_depth=random.uniform(0.1, 0.5)
        )
        genome.integrative = IntegrativeHealth(
            hardware_integration=random.uniform(0.4, 0.8),
            software_coherence=random.uniform(0.3, 0.7),
            system_unity=random.uniform(0.2, 0.6)
        )
        genome.evolutionary = EvolutionaryPotential(
            todo_count=random.randint(10, 100),
            fixme_count=random.randint(5, 50),
            implementation_depth=random.uniform(0.3, 0.7),
            self_improvement_capacity=random.uniform(0.4, 0.8)
        )
    
    def self_generate(self, parent: Genome) -> Genome:
        """
        Generate offspring through asexual reproduction.
        
        The offspring inherits the parent's genome with mutations,
        creating a new generation in the lineage.
        """
        offspring = parent.replicate(self.config.mutation_rate)
        
        # Apply dimensional mutations
        self._mutate_dimensions(offspring, parent)
        
        offspring.calculate_fitness()
        return offspring
    
    def self_reproduce(self, parent1: Genome, parent2: Genome) -> Genome:
        """
        Generate offspring through sexual reproduction.
        
        Combines genetic material from two parents through crossover,
        then applies mutations.
        """
        offspring = parent1.reproduce(parent2)
        
        # Crossover dimensional assessments
        self._crossover_dimensions(offspring, parent1, parent2)
        
        # Apply mutations
        self._mutate_dimensions(offspring, offspring)
        
        offspring.calculate_fitness()
        return offspring
    
    def _mutate_dimensions(self, offspring: Genome, reference: Genome):
        """Apply mutations to dimensional assessments"""
        rate = self.config.mutation_rate
        
        # Ontological mutations
        if random.random() < rate:
            offspring.ontological.foundation_integrity = self._mutate_value(
                reference.ontological.foundation_integrity)
        if random.random() < rate:
            offspring.ontological.core_completeness = self._mutate_value(
                reference.ontological.core_completeness)
        if random.random() < rate:
            offspring.ontological.specialized_features = self._mutate_value(
                reference.ontological.specialized_features)
        
        # Teleological mutations
        if random.random() < rate:
            offspring.teleological.roadmap_alignment = self._mutate_value(
                reference.teleological.roadmap_alignment)
        if random.random() < rate:
            offspring.teleological.actualization_trajectory = self._mutate_value(
                reference.teleological.actualization_trajectory)
        
        # Cognitive mutations
        if random.random() < rate:
            offspring.cognitive.inference_quality = self._mutate_value(
                reference.cognitive.inference_quality)
        if random.random() < rate:
            offspring.cognitive.meta_cognitive_depth = self._mutate_value(
                reference.cognitive.meta_cognitive_depth)
        
        # Integrative mutations
        if random.random() < rate:
            offspring.integrative.system_unity = self._mutate_value(
                reference.integrative.system_unity)
        
        # Evolutionary mutations
        if random.random() < rate:
            offspring.evolutionary.implementation_depth = self._mutate_value(
                reference.evolutionary.implementation_depth)
        if random.random() < rate:
            offspring.evolutionary.self_improvement_capacity = self._mutate_value(
                reference.evolutionary.self_improvement_capacity)
    
    def _crossover_dimensions(self, offspring: Genome, p1: Genome, p2: Genome):
        """Crossover dimensional assessments from two parents"""
        # Random selection from each parent
        offspring.ontological = copy.deepcopy(
            p1.ontological if random.random() < 0.5 else p2.ontological)
        offspring.teleological = copy.deepcopy(
            p1.teleological if random.random() < 0.5 else p2.teleological)
        offspring.cognitive = copy.deepcopy(
            p1.cognitive if random.random() < 0.5 else p2.cognitive)
        offspring.integrative = copy.deepcopy(
            p1.integrative if random.random() < 0.5 else p2.integrative)
        offspring.evolutionary = copy.deepcopy(
            p1.evolutionary if random.random() < 0.5 else p2.evolutionary)
    
    def _mutate_value(self, value: float, sigma: float = 0.1) -> float:
        """Mutate a single value with Gaussian noise"""
        return max(0.0, min(1.0, value + random.gauss(0, sigma)))
    
    def self_optimize(self, genome: Genome, iterations: int = 10) -> Genome:
        """
        Self-optimize a genome through iterative improvement.
        
        Attempts small mutations and keeps improvements.
        """
        best = copy.deepcopy(genome)
        best.calculate_fitness()
        
        for _ in range(iterations):
            candidate = self.self_generate(best)
            
            if candidate.fitness > best.fitness:
                best = candidate
        
        return best
    
    def select_parents(self, method: SelectionMethod = SelectionMethod.TOURNAMENT) -> Tuple[Genome, Genome]:
        """Select two parents for reproduction"""
        if method == SelectionMethod.TOURNAMENT:
            return self._tournament_selection(), self._tournament_selection()
        elif method == SelectionMethod.ROULETTE:
            return self._roulette_selection(), self._roulette_selection()
        elif method == SelectionMethod.RANK:
            return self._rank_selection(), self._rank_selection()
        else:
            return self._elitist_selection()
    
    def _tournament_selection(self) -> Genome:
        """Tournament selection"""
        tournament = random.sample(self.population, min(self.config.tournament_size, len(self.population)))
        return max(tournament, key=lambda g: g.fitness)
    
    def _roulette_selection(self) -> Genome:
        """Roulette wheel selection"""
        total_fitness = sum(g.fitness for g in self.population)
        if total_fitness == 0:
            return random.choice(self.population)
        
        pick = random.uniform(0, total_fitness)
        current = 0
        for genome in self.population:
            current += genome.fitness
            if current >= pick:
                return genome
        return self.population[-1]
    
    def _rank_selection(self) -> Genome:
        """Rank-based selection"""
        sorted_pop = sorted(self.population, key=lambda g: g.fitness)
        ranks = list(range(1, len(sorted_pop) + 1))
        total_rank = sum(ranks)
        
        pick = random.uniform(0, total_rank)
        current = 0
        for i, genome in enumerate(sorted_pop):
            current += ranks[i]
            if current >= pick:
                return genome
        return sorted_pop[-1]
    
    def _elitist_selection(self) -> Tuple[Genome, Genome]:
        """Elitist selection - returns top two"""
        sorted_pop = sorted(self.population, key=lambda g: g.fitness, reverse=True)
        return sorted_pop[0], sorted_pop[1] if len(sorted_pop) > 1 else sorted_pop[0]
    
    def evolve_generation(self) -> GenerationStats:
        """Evolve one generation"""
        new_population = []
        
        # Elitism - keep best individuals
        elite_count = max(1, int(self.config.elitism_rate * self.config.population_size))
        sorted_pop = sorted(self.population, key=lambda g: g.fitness, reverse=True)
        new_population.extend(copy.deepcopy(g) for g in sorted_pop[:elite_count])
        
        # Generate rest of population
        while len(new_population) < self.config.population_size:
            if random.random() < self.config.crossover_rate:
                # Sexual reproduction
                p1, p2 = self.select_parents()
                offspring = self.self_reproduce(p1, p2)
            else:
                # Asexual reproduction
                parent = self._tournament_selection()
                offspring = self.self_generate(parent)
            
            new_population.append(offspring)
        
        # Update population
        old_best = self.best_genome.fitness if self.best_genome else 0
        self.population = new_population
        self._update_best()
        
        # Calculate statistics
        fitnesses = [g.fitness for g in self.population]
        diversity = self._calculate_diversity()
        
        improvements = 1 if self.best_genome.fitness > old_best else 0
        if improvements == 0:
            self.stagnation_count += 1
        else:
            self.stagnation_count = 0
        
        stats = GenerationStats(
            generation=self.generation,
            best_fitness=max(fitnesses),
            avg_fitness=sum(fitnesses) / len(fitnesses),
            worst_fitness=min(fitnesses),
            diversity=diversity,
            improvements=improvements,
            stagnation_count=self.stagnation_count
        )
        
        self.history.append(stats)
        self.generation += 1
        
        # Trigger callbacks
        for callback in self.callbacks['on_generation']:
            callback(stats)
        
        if improvements > 0:
            for callback in self.callbacks['on_improvement']:
                callback(self.best_genome)
        
        return stats
    
    def _update_best(self):
        """Update the best genome"""
        if self.population:
            current_best = max(self.population, key=lambda g: g.fitness)
            if self.best_genome is None or current_best.fitness > self.best_genome.fitness:
                self.best_genome = copy.deepcopy(current_best)
    
    def _calculate_diversity(self) -> float:
        """Calculate population diversity"""
        if len(self.population) < 2:
            return 0.0
        
        fitnesses = [g.fitness for g in self.population]
        mean_fitness = sum(fitnesses) / len(fitnesses)
        variance = sum((f - mean_fitness) ** 2 for f in fitnesses) / len(fitnesses)
        return math.sqrt(variance)
    
    def evolve(self, generations: Optional[int] = None) -> List[GenerationStats]:
        """
        Run evolution for specified generations or until fitness threshold.
        
        Returns history of generation statistics.
        """
        max_gen = generations or self.config.max_generations
        
        print("╔═══════════════════════════════════════════════════════════════╗")
        print("║              ONTOGENESIS EVOLUTION INITIATED                   ║")
        print("╠═══════════════════════════════════════════════════════════════╣")
        print(f"║  Population Size: {self.config.population_size:4d}                                    ║")
        print(f"║  Max Generations: {max_gen:4d}                                    ║")
        print(f"║  Fitness Target:  {self.config.fitness_threshold:.2f}                                    ║")
        print("╚═══════════════════════════════════════════════════════════════╝")
        
        for gen in range(max_gen):
            stats = self.evolve_generation()
            
            # Progress output
            if gen % 10 == 0 or stats.best_fitness >= self.config.fitness_threshold:
                stage = self.best_genome.get_development_stage().name
                print(f"  Gen {gen:4d} | Best: {stats.best_fitness:.4f} | "
                      f"Avg: {stats.avg_fitness:.4f} | Stage: {stage}")
            
            # Check termination conditions
            if stats.best_fitness >= self.config.fitness_threshold:
                print(f"\n  ✓ Fitness threshold reached at generation {gen}")
                break
            
            if self.stagnation_count >= self.config.stagnation_limit:
                print(f"\n  ⚠ Stagnation limit reached at generation {gen}")
                # Inject diversity
                self._inject_diversity()
                self.stagnation_count = 0
        
        # Check for transcendence
        if self.best_genome and self.best_genome.get_development_stage() == DevelopmentStage.TRANSCENDENT:
            print("\n  ⚡ TRANSCENDENCE ACHIEVED ⚡")
            for callback in self.callbacks['on_transcendence']:
                callback(self.best_genome)
        
        return self.history
    
    def _inject_diversity(self):
        """Inject diversity into stagnant population"""
        # Replace worst 20% with random new genomes
        replace_count = max(1, int(0.2 * len(self.population)))
        sorted_pop = sorted(self.population, key=lambda g: g.fitness, reverse=True)
        
        for i in range(replace_count):
            new_genome = GenomeFactory.create_primordial()
            self._randomize_assessments(new_genome)
            new_genome.calculate_fitness()
            sorted_pop[-(i+1)] = new_genome
        
        self.population = sorted_pop
    
    def self_repair(self, genome: Genome) -> Genome:
        """
        Identify and repair weaknesses in a genome.
        
        Analyzes dimensional assessments and applies targeted improvements.
        """
        repaired = copy.deepcopy(genome)
        
        # Identify weak dimensions
        dimensions = {
            'ontological': repaired.ontological.overall,
            'teleological': repaired.teleological.overall,
            'cognitive': repaired.cognitive.overall,
            'integrative': repaired.integrative.overall,
            'evolutionary': repaired.evolutionary.evolutionary_fitness
        }
        
        # Find weakest dimension
        weakest = min(dimensions, key=dimensions.get)
        
        # Apply targeted repair
        if weakest == 'ontological':
            repaired.ontological.foundation_integrity = min(1.0, 
                repaired.ontological.foundation_integrity + 0.1)
            repaired.ontological.core_completeness = min(1.0,
                repaired.ontological.core_completeness + 0.1)
        elif weakest == 'teleological':
            repaired.teleological.roadmap_alignment = min(1.0,
                repaired.teleological.roadmap_alignment + 0.1)
            repaired.teleological.purpose_clarity = min(1.0,
                repaired.teleological.purpose_clarity + 0.1)
        elif weakest == 'cognitive':
            repaired.cognitive.inference_quality = min(1.0,
                repaired.cognitive.inference_quality + 0.1)
            repaired.cognitive.meta_cognitive_depth = min(1.0,
                repaired.cognitive.meta_cognitive_depth + 0.1)
        elif weakest == 'integrative':
            repaired.integrative.system_unity = min(1.0,
                repaired.integrative.system_unity + 0.1)
            repaired.integrative.software_coherence = min(1.0,
                repaired.integrative.software_coherence + 0.1)
        else:  # evolutionary
            repaired.evolutionary.implementation_depth = min(1.0,
                repaired.evolutionary.implementation_depth + 0.1)
            repaired.evolutionary.self_improvement_capacity = min(1.0,
                repaired.evolutionary.self_improvement_capacity + 0.1)
        
        repaired.calculate_fitness()
        return repaired
    
    def register_callback(self, event: str, callback: Callable):
        """Register a callback for evolution events"""
        if event in self.callbacks:
            self.callbacks[event].append(callback)
    
    def get_evolution_report(self) -> Dict:
        """Generate a comprehensive evolution report"""
        if not self.history:
            return {'status': 'not_started'}
        
        return {
            'generations': self.generation,
            'best_fitness': self.best_genome.fitness if self.best_genome else 0,
            'best_stage': self.best_genome.get_development_stage().name if self.best_genome else 'N/A',
            'population_size': len(self.population),
            'avg_fitness': sum(g.fitness for g in self.population) / len(self.population),
            'diversity': self._calculate_diversity(),
            'stagnation_count': self.stagnation_count,
            'history_length': len(self.history),
            'best_genome': self.best_genome.to_dict() if self.best_genome else None
        }


class CollectiveIntelligence:
    """
    Multi-genome collective intelligence system.
    
    Enables distributed cognition across multiple ontogenesis instances.
    """
    
    def __init__(self):
        self.members: List[Genome] = []
        self.shared_knowledge: Dict = {}
        self.collective_fitness: float = 0.0
    
    def add_member(self, genome: Genome):
        """Add a genome to the collective"""
        self.members.append(genome)
        self._update_collective_fitness()
    
    def remove_member(self, genome_id: str):
        """Remove a genome from the collective"""
        self.members = [g for g in self.members if g.id != genome_id]
        self._update_collective_fitness()
    
    def _update_collective_fitness(self):
        """Update collective fitness based on members"""
        if not self.members:
            self.collective_fitness = 0.0
            return
        
        # Collective fitness is greater than sum of parts (synergy)
        individual_sum = sum(g.fitness for g in self.members)
        synergy_bonus = 0.1 * len(self.members) * (len(self.members) - 1) / 2
        self.collective_fitness = individual_sum + synergy_bonus
    
    def collective_inference(self, prompt: str) -> Dict:
        """
        Distributed inference across the collective.
        
        Each member contributes based on their cognitive dimension strength.
        """
        if not self.members:
            return {'error': 'No members in collective'}
        
        contributions = []
        for member in self.members:
            weight = member.cognitive.overall
            contributions.append({
                'member_id': member.id,
                'weight': weight,
                'stage': member.get_development_stage().name
            })
        
        return {
            'prompt': prompt,
            'contributions': contributions,
            'collective_fitness': self.collective_fitness,
            'member_count': len(self.members)
        }
    
    def evolve_collectively(self, generations: int = 10) -> List[Genome]:
        """
        Evolve the collective through inter-member reproduction.
        
        Members reproduce with each other to create improved offspring.
        """
        engine = OntogenesisEngine()
        engine.population = self.members
        engine.evolve(generations)
        
        self.members = engine.population
        self._update_collective_fitness()
        
        return self.members
