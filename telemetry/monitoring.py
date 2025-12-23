"""
Ontogenesis Engine - Telemetry & Monitoring Module
===================================================

Implements comprehensive monitoring for the cognitive architecture:
- Real-time performance metrics
- Health assessment
- Event logging
- Visualization dashboards

Based on Cosmos System 5 monitoring patterns and Marduk telemetry.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Callable, Any
from enum import Enum, auto
from datetime import datetime
import time
import json
import asyncio
from collections import deque

import sys
sys.path.append('/home/ubuntu/ontogenesis-engine')

from core.genome import Genome, DevelopmentStage


class MetricType(Enum):
    """Types of metrics"""
    COUNTER = auto()    # Monotonically increasing
    GAUGE = auto()      # Point-in-time value
    HISTOGRAM = auto()  # Distribution of values
    SUMMARY = auto()    # Statistical summary


class AlertSeverity(Enum):
    """Alert severity levels"""
    INFO = auto()
    WARNING = auto()
    ERROR = auto()
    CRITICAL = auto()


@dataclass
class Metric:
    """A single metric measurement"""
    name: str
    type: MetricType
    value: float
    timestamp: float = field(default_factory=time.time)
    labels: Dict[str, str] = field(default_factory=dict)
    
    def to_prometheus(self) -> str:
        """Export in Prometheus format"""
        labels_str = ""
        if self.labels:
            pairs = [f'{k}="{v}"' for k, v in self.labels.items()]
            labels_str = "{" + ",".join(pairs) + "}"
        return f"{self.name}{labels_str} {self.value} {int(self.timestamp * 1000)}"


@dataclass
class Alert:
    """An alert notification"""
    id: str
    severity: AlertSeverity
    message: str
    source: str
    timestamp: float = field(default_factory=time.time)
    resolved: bool = False
    resolved_at: Optional[float] = None
    
    def to_dict(self) -> Dict:
        return {
            'id': self.id,
            'severity': self.severity.name,
            'message': self.message,
            'source': self.source,
            'timestamp': self.timestamp,
            'resolved': self.resolved,
            'resolved_at': self.resolved_at
        }


@dataclass
class HealthStatus:
    """Health status of a component"""
    component: str
    healthy: bool
    status: str
    last_check: float
    details: Dict = field(default_factory=dict)


class MetricsCollector:
    """
    Collects and manages metrics from all system components.
    
    Implements Prometheus-compatible metric collection.
    """
    
    def __init__(self, max_history: int = 1000):
        self.metrics: Dict[str, deque] = {}
        self.max_history = max_history
        self.labels: Dict[str, str] = {}
    
    def set_labels(self, labels: Dict[str, str]):
        """Set default labels for all metrics"""
        self.labels = labels
    
    def record(self, name: str, value: float, metric_type: MetricType = MetricType.GAUGE,
               labels: Optional[Dict[str, str]] = None):
        """Record a metric value"""
        all_labels = {**self.labels, **(labels or {})}
        metric = Metric(name=name, type=metric_type, value=value, labels=all_labels)
        
        if name not in self.metrics:
            self.metrics[name] = deque(maxlen=self.max_history)
        
        self.metrics[name].append(metric)
    
    def increment(self, name: str, value: float = 1.0, labels: Optional[Dict[str, str]] = None):
        """Increment a counter metric"""
        if name in self.metrics and self.metrics[name]:
            current = self.metrics[name][-1].value
            self.record(name, current + value, MetricType.COUNTER, labels)
        else:
            self.record(name, value, MetricType.COUNTER, labels)
    
    def get_latest(self, name: str) -> Optional[Metric]:
        """Get the latest value of a metric"""
        if name in self.metrics and self.metrics[name]:
            return self.metrics[name][-1]
        return None
    
    def get_history(self, name: str, limit: int = 100) -> List[Metric]:
        """Get metric history"""
        if name not in self.metrics:
            return []
        return list(self.metrics[name])[-limit:]
    
    def get_all_latest(self) -> Dict[str, Metric]:
        """Get latest values for all metrics"""
        return {name: self.get_latest(name) for name in self.metrics}
    
    def export_prometheus(self) -> str:
        """Export all metrics in Prometheus format"""
        lines = []
        for name, history in self.metrics.items():
            if history:
                lines.append(history[-1].to_prometheus())
        return "\n".join(lines)


class AlertManager:
    """
    Manages alerts and notifications.
    """
    
    def __init__(self, max_alerts: int = 100):
        self.alerts: deque = deque(maxlen=max_alerts)
        self.handlers: List[Callable[[Alert], None]] = []
        self.alert_counter = 0
    
    def register_handler(self, handler: Callable[[Alert], None]):
        """Register an alert handler"""
        self.handlers.append(handler)
    
    def fire(self, severity: AlertSeverity, message: str, source: str) -> Alert:
        """Fire a new alert"""
        self.alert_counter += 1
        alert = Alert(
            id=f"alert-{self.alert_counter}",
            severity=severity,
            message=message,
            source=source
        )
        
        self.alerts.append(alert)
        
        # Notify handlers
        for handler in self.handlers:
            try:
                handler(alert)
            except Exception as e:
                print(f"Alert handler error: {e}")
        
        return alert
    
    def resolve(self, alert_id: str):
        """Resolve an alert"""
        for alert in self.alerts:
            if alert.id == alert_id:
                alert.resolved = True
                alert.resolved_at = time.time()
                break
    
    def get_active(self) -> List[Alert]:
        """Get all active (unresolved) alerts"""
        return [a for a in self.alerts if not a.resolved]
    
    def get_by_severity(self, severity: AlertSeverity) -> List[Alert]:
        """Get alerts by severity"""
        return [a for a in self.alerts if a.severity == severity]


class HealthChecker:
    """
    Performs health checks on system components.
    """
    
    def __init__(self):
        self.checks: Dict[str, Callable[[], HealthStatus]] = {}
        self.last_results: Dict[str, HealthStatus] = {}
    
    def register_check(self, name: str, check_fn: Callable[[], HealthStatus]):
        """Register a health check"""
        self.checks[name] = check_fn
    
    def run_check(self, name: str) -> Optional[HealthStatus]:
        """Run a specific health check"""
        if name not in self.checks:
            return None
        
        try:
            result = self.checks[name]()
            self.last_results[name] = result
            return result
        except Exception as e:
            result = HealthStatus(
                component=name,
                healthy=False,
                status=f"Check failed: {e}",
                last_check=time.time()
            )
            self.last_results[name] = result
            return result
    
    def run_all(self) -> Dict[str, HealthStatus]:
        """Run all health checks"""
        results = {}
        for name in self.checks:
            results[name] = self.run_check(name)
        return results
    
    def is_healthy(self) -> bool:
        """Check if all components are healthy"""
        results = self.run_all()
        return all(r.healthy for r in results.values() if r)


class TelemetryDashboard:
    """
    Real-time telemetry dashboard.
    """
    
    def __init__(self, metrics: MetricsCollector, alerts: AlertManager, 
                 health: HealthChecker):
        self.metrics = metrics
        self.alerts = alerts
        self.health = health
    
    def render_ascii(self) -> str:
        """Render ASCII dashboard"""
        # Get latest metrics
        latest = self.metrics.get_all_latest()
        
        # Get health status
        health_results = self.health.run_all()
        
        # Get active alerts
        active_alerts = self.alerts.get_active()
        
        # Build dashboard
        lines = [
            "╔══════════════════════════════════════════════════════════════════════════╗",
            "║                    ONTOGENESIS ENGINE TELEMETRY                          ║",
            "╠══════════════════════════════════════════════════════════════════════════╣",
            "║                                                                          ║",
            "║  METRICS:                                                                ║",
        ]
        
        for name, metric in list(latest.items())[:5]:
            if metric:
                lines.append(f"║    {name:<30} {metric.value:>15.4f}               ║")
        
        lines.extend([
            "║                                                                          ║",
            "║  HEALTH:                                                                 ║",
        ])
        
        for name, status in list(health_results.items())[:3]:
            if status:
                icon = "✓" if status.healthy else "✗"
                lines.append(f"║    {icon} {name:<30} {status.status:<20}       ║")
        
        lines.extend([
            "║                                                                          ║",
            f"║  ACTIVE ALERTS: {len(active_alerts):<5}                                              ║",
        ])
        
        for alert in active_alerts[:3]:
            lines.append(f"║    [{alert.severity.name}] {alert.message[:40]:<40}       ║")
        
        lines.extend([
            "║                                                                          ║",
            "╚══════════════════════════════════════════════════════════════════════════╝"
        ])
        
        return "\n".join(lines)
    
    def to_json(self) -> str:
        """Export dashboard data as JSON"""
        data = {
            'timestamp': time.time(),
            'metrics': {
                name: {'value': m.value, 'type': m.type.name}
                for name, m in self.metrics.get_all_latest().items()
                if m
            },
            'health': {
                name: {
                    'healthy': s.healthy,
                    'status': s.status,
                    'last_check': s.last_check
                }
                for name, s in self.health.last_results.items()
            },
            'alerts': [a.to_dict() for a in self.alerts.get_active()]
        }
        return json.dumps(data, indent=2)


class OntogenesisMonitor:
    """
    Specialized monitor for ontogenesis engine.
    
    Tracks genome evolution, entelechy dimensions, and cognitive performance.
    """
    
    def __init__(self):
        self.metrics = MetricsCollector()
        self.alerts = AlertManager()
        self.health = HealthChecker()
        self.dashboard = TelemetryDashboard(self.metrics, self.alerts, self.health)
        
        # Set default labels
        self.metrics.set_labels({'engine': 'ontogenesis'})
        
        # Register default health checks
        self._register_default_checks()
    
    def _register_default_checks(self):
        """Register default health checks"""
        def check_metrics():
            return HealthStatus(
                component='metrics_collector',
                healthy=True,
                status='operational',
                last_check=time.time()
            )
        
        def check_alerts():
            critical = len(self.alerts.get_by_severity(AlertSeverity.CRITICAL))
            return HealthStatus(
                component='alert_manager',
                healthy=critical == 0,
                status=f'{critical} critical alerts' if critical else 'no critical alerts',
                last_check=time.time()
            )
        
        self.health.register_check('metrics', check_metrics)
        self.health.register_check('alerts', check_alerts)
    
    def track_genome(self, genome: Genome):
        """Track genome metrics"""
        self.metrics.record('genome_fitness', genome.fitness)
        self.metrics.record('genome_actualization', genome.actualization_level)
        self.metrics.record('genome_generation', genome.generation)
        
        # Track dimensional health
        self.metrics.record('dimension_ontological', genome.ontological.overall)
        self.metrics.record('dimension_teleological', genome.teleological.overall)
        self.metrics.record('dimension_cognitive', genome.cognitive.overall)
        self.metrics.record('dimension_integrative', genome.integrative.overall)
        self.metrics.record('dimension_evolutionary', genome.evolutionary.evolutionary_fitness)
        
        # Check for alerts
        if genome.fitness < 0.3:
            self.alerts.fire(
                AlertSeverity.WARNING,
                f"Low genome fitness: {genome.fitness:.2%}",
                'genome_monitor'
            )
        
        if genome.get_development_stage() == DevelopmentStage.TRANSCENDENT:
            self.alerts.fire(
                AlertSeverity.INFO,
                "Genome has achieved transcendence!",
                'genome_monitor'
            )
    
    def track_evolution(self, generation: int, best_fitness: float, avg_fitness: float):
        """Track evolution metrics"""
        self.metrics.record('evolution_generation', generation)
        self.metrics.record('evolution_best_fitness', best_fitness)
        self.metrics.record('evolution_avg_fitness', avg_fitness)
        self.metrics.increment('evolution_total_generations')
    
    def track_inference(self, tokens_per_sec: float, latency_ms: float):
        """Track inference metrics"""
        self.metrics.record('inference_tokens_per_sec', tokens_per_sec)
        self.metrics.record('inference_latency_ms', latency_ms)
        self.metrics.increment('inference_total_requests')
    
    def track_triad(self, triad_name: str, service_count: int, messages_processed: int):
        """Track triad metrics"""
        self.metrics.record(f'triad_{triad_name}_services', service_count,
                           labels={'triad': triad_name})
        self.metrics.record(f'triad_{triad_name}_messages', messages_processed,
                           labels={'triad': triad_name})
    
    def render_status(self) -> str:
        """Render current status"""
        return self.dashboard.render_ascii()
    
    def export_metrics(self) -> str:
        """Export metrics in Prometheus format"""
        return self.metrics.export_prometheus()


class EventLogger:
    """
    Event logging for the ontogenesis engine.
    """
    
    def __init__(self, max_events: int = 10000):
        self.events: deque = deque(maxlen=max_events)
        self.handlers: List[Callable[[Dict], None]] = []
    
    def log(self, event_type: str, message: str, data: Optional[Dict] = None):
        """Log an event"""
        event = {
            'timestamp': time.time(),
            'datetime': datetime.now().isoformat(),
            'type': event_type,
            'message': message,
            'data': data or {}
        }
        
        self.events.append(event)
        
        # Notify handlers
        for handler in self.handlers:
            try:
                handler(event)
            except Exception as e:
                print(f"Event handler error: {e}")
    
    def register_handler(self, handler: Callable[[Dict], None]):
        """Register an event handler"""
        self.handlers.append(handler)
    
    def get_events(self, event_type: Optional[str] = None, 
                   limit: int = 100) -> List[Dict]:
        """Get events, optionally filtered by type"""
        events = list(self.events)
        if event_type:
            events = [e for e in events if e['type'] == event_type]
        return events[-limit:]
    
    def search(self, query: str, limit: int = 100) -> List[Dict]:
        """Search events by message content"""
        results = []
        for event in reversed(self.events):
            if query.lower() in event['message'].lower():
                results.append(event)
                if len(results) >= limit:
                    break
        return results


# Create global monitor instance
_monitor: Optional[OntogenesisMonitor] = None

def get_monitor() -> OntogenesisMonitor:
    """Get or create the global monitor instance"""
    global _monitor
    if _monitor is None:
        _monitor = OntogenesisMonitor()
    return _monitor
