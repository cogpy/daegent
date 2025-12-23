"""
Ontogenesis Engine - NPU Interface Module
==========================================

Implements the GGUF-backed LLM Neural Processing Unit coprocessor interface
with hardware-style MMIO registers and entelechy-aware self-actualization.

Based on the NPU specification with VirtualPCB device driver architecture.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Callable, Any
from enum import Enum, auto, IntFlag
import struct
import time
import asyncio
from abc import ABC, abstractmethod

import sys
sys.path.append('/home/ubuntu/ontogenesis-engine')

from core.genome import Genome, DevelopmentStage


# =============================================================================
# MEMORY-MAPPED REGISTER DEFINITIONS
# =============================================================================

class NPURegister(Enum):
    """Memory-mapped register addresses for NPU coprocessor"""
    REG_BASE             = 0x40001000  # PERIPH (peripheral) space
    REG_CMD              = 0x40001000  # Command register
    REG_STATUS           = 0x40001004  # Status register
    REG_PROMPT_ADDR      = 0x40001008  # Prompt address
    REG_PROMPT_LEN       = 0x4000100C  # Prompt length
    REG_N_PREDICT        = 0x40001010  # Number of tokens to predict
    REG_TOKEN_OUT        = 0x40001014  # Output token register
    REG_TOKEN_READY      = 0x40001018  # Token ready flag
    REG_MODEL_ID         = 0x4000101C  # Model identifier
    REG_CTX_USED         = 0x40001020  # Context used
    REG_ERROR_CODE       = 0x40001024  # Error code
    REG_PERF_TOKENS_SEC  = 0x40001028  # Performance: tokens/sec


class CommandBits(IntFlag):
    """Command register bit definitions"""
    CMD_RESET      = 0x01  # Reset device state
    CMD_LOAD_MODEL = 0x02  # Load GGUF model
    CMD_START_INF  = 0x04  # Start inference
    CMD_SOFT_STOP  = 0x08  # Gracefully stop generation


class StatusBits(IntFlag):
    """Status register bit definitions"""
    STATUS_IDLE        = 0x00  # Device ready
    STATUS_BUSY        = 0x01  # Inference in progress
    STATUS_EOG         = 0x02  # End-of-generation
    STATUS_ERROR       = 0x04  # Error condition
    STATUS_MODEL_READY = 0x08  # Model loaded
    STATUS_TOKEN_READY = 0x10  # Token available


# =============================================================================
# CONFIGURATION STRUCTURES
# =============================================================================

@dataclass
class LlamaModelConfig:
    """Configuration for LLM model"""
    model_path: str = ""
    model_name: str = ""
    n_ctx: int = 4096           # Context window size
    n_threads: int = 4          # CPU threads
    n_gpu_layers: int = 0       # GPU layers (0 = CPU only)
    batch_size: int = 1         # Batch size
    offload_kv_cache: bool = False
    low_vram_mode: bool = False


@dataclass
class LlamaSequenceConfig:
    """Configuration for inference sequence"""
    n_predict: int = 128
    max_ctx: int = 4096
    echo_prompt: bool = False
    stream_tokens: bool = True
    system_prompt: str = ""
    temperature: float = 0.7
    top_p: float = 0.9
    top_k: int = 40


@dataclass
class LlamaTelemetry:
    """Telemetry data for NPU"""
    tokens_per_second: float = 0.0
    total_tokens_generated: int = 0
    total_prompts: int = 0
    last_prompt_tokens: int = 0
    last_completion_tokens: int = 0
    last_inference_start: float = 0.0
    last_inference_end: float = 0.0
    
    @property
    def avg_inference_time(self) -> float:
        if self.last_inference_start and self.last_inference_end:
            return self.last_inference_end - self.last_inference_start
        return 0.0


# =============================================================================
# VIRTUAL PCB MEMORY INTERFACE
# =============================================================================

class VirtualPCB:
    """
    Virtual Printed Circuit Board memory interface.
    
    Provides memory-mapped I/O for device drivers.
    """
    
    def __init__(self):
        # Memory regions
        self.periph_memory: Dict[int, int] = {}  # Peripheral registers
        self.sram_memory: Dict[int, int] = {}    # SRAM for prompts/KV-cache
        self.flash_memory: Dict[int, int] = {}   # Flash for model storage
        
        # Region boundaries
        self.PERIPH_BASE = 0x40000000
        self.PERIPH_END  = 0x40010000
        self.SRAM_BASE   = 0x20000000
        self.SRAM_END    = 0x20100000
        self.FLASH_BASE  = 0x08000000
        self.FLASH_END   = 0x08800000
        
        # Attached drivers
        self.drivers: List['DeviceDriver'] = []
    
    def read_memory(self, addr: int) -> int:
        """Read a byte from memory"""
        if self.PERIPH_BASE <= addr < self.PERIPH_END:
            return self.periph_memory.get(addr, 0)
        elif self.SRAM_BASE <= addr < self.SRAM_END:
            return self.sram_memory.get(addr, 0)
        elif self.FLASH_BASE <= addr < self.FLASH_END:
            return self.flash_memory.get(addr, 0)
        return 0
    
    def write_memory(self, addr: int, value: int):
        """Write a byte to memory"""
        value = value & 0xFF  # Ensure byte-sized
        if self.PERIPH_BASE <= addr < self.PERIPH_END:
            self.periph_memory[addr] = value
        elif self.SRAM_BASE <= addr < self.SRAM_END:
            self.sram_memory[addr] = value
        elif self.FLASH_BASE <= addr < self.FLASH_END:
            self.flash_memory[addr] = value
    
    def attach_driver(self, driver: 'DeviceDriver'):
        """Attach a device driver to the PCB"""
        self.drivers.append(driver)
        driver.load(self)


class DeviceDriver(ABC):
    """Abstract base class for device drivers"""
    
    def __init__(self):
        self.pcb: Optional[VirtualPCB] = None
    
    @abstractmethod
    def load(self, pcb: VirtualPCB) -> bool:
        """Attach to PCB"""
        pass
    
    @abstractmethod
    def initialize(self) -> bool:
        """Initialize hardware"""
        pass
    
    @abstractmethod
    def probe(self) -> bool:
        """Detect device"""
        pass
    
    @abstractmethod
    def remove(self) -> bool:
        """Cleanup"""
        pass
    
    def write_reg32(self, addr: int, value: int):
        """Write 32-bit value to register"""
        if self.pcb:
            for i in range(4):
                byte = (value >> (8 * i)) & 0xFF
                self.pcb.write_memory(addr + i, byte)
    
    def read_reg32(self, addr: int) -> int:
        """Read 32-bit value from register"""
        if self.pcb:
            value = 0
            for i in range(4):
                byte = self.pcb.read_memory(addr + i)
                value |= byte << (8 * i)
            return value
        return 0


# =============================================================================
# LLAMA COPROCESSOR DRIVER
# =============================================================================

class LlamaCoprocessorDriver(DeviceDriver):
    """
    GGUF-backed LLM coprocessor driver.
    
    Implements hardware-style MMIO interface for LLM inference,
    treating the LLM as a peripheral device with registers.
    """
    
    def __init__(self):
        super().__init__()
        self.model_config = LlamaModelConfig()
        self.telemetry = LlamaTelemetry()
        self.genome: Optional[Genome] = None
        self.model_loaded = False
        self.inference_active = False
        self.token_buffer: List[int] = []
        self.callbacks: Dict[str, Callable] = {}
    
    def load(self, pcb: VirtualPCB) -> bool:
        """Attach to PCB"""
        self.pcb = pcb
        # Initialize status register
        self.write_reg32(NPURegister.REG_STATUS.value, StatusBits.STATUS_IDLE)
        return True
    
    def initialize(self) -> bool:
        """Initialize hardware"""
        # Reset all registers
        self.write_reg32(NPURegister.REG_CMD.value, 0)
        self.write_reg32(NPURegister.REG_STATUS.value, StatusBits.STATUS_IDLE)
        self.write_reg32(NPURegister.REG_ERROR_CODE.value, 0)
        return True
    
    def probe(self) -> bool:
        """Detect device"""
        # Check if registers are accessible
        self.write_reg32(NPURegister.REG_MODEL_ID.value, 0xDEADBEEF)
        return self.read_reg32(NPURegister.REG_MODEL_ID.value) == 0xDEADBEEF
    
    def remove(self) -> bool:
        """Cleanup"""
        self.model_loaded = False
        self.inference_active = False
        return True
    
    def set_model_config(self, config: LlamaModelConfig):
        """Set model configuration"""
        self.model_config = config
    
    def set_genome(self, genome: Genome):
        """Attach genome for entelechy tracking"""
        self.genome = genome
    
    def load_model(self) -> bool:
        """
        Load GGUF model.
        
        In production, this would load the actual model.
        Currently implements stub behavior.
        """
        # Set busy status
        status = self.read_reg32(NPURegister.REG_STATUS.value)
        status |= StatusBits.STATUS_BUSY
        self.write_reg32(NPURegister.REG_STATUS.value, status)
        
        # Simulate model loading
        print(f"[NPU] Loading model: {self.model_config.model_name}")
        print(f"[NPU] Context size: {self.model_config.n_ctx}")
        print(f"[NPU] Threads: {self.model_config.n_threads}")
        
        # Mark model ready
        status = self.read_reg32(NPURegister.REG_STATUS.value)
        status &= ~StatusBits.STATUS_BUSY
        status |= StatusBits.STATUS_MODEL_READY
        self.write_reg32(NPURegister.REG_STATUS.value, status)
        
        self.model_loaded = True
        return True
    
    def configure_inference(self, prompt_addr: int, prompt_len: int, 
                           seq_cfg: LlamaSequenceConfig) -> bool:
        """Configure inference parameters"""
        self.write_reg32(NPURegister.REG_PROMPT_ADDR.value, prompt_addr)
        self.write_reg32(NPURegister.REG_PROMPT_LEN.value, prompt_len)
        self.write_reg32(NPURegister.REG_N_PREDICT.value, seq_cfg.n_predict)
        return True
    
    def start_inference(self) -> bool:
        """Start inference operation"""
        if not self.model_loaded:
            self.write_reg32(NPURegister.REG_ERROR_CODE.value, 1)
            status = self.read_reg32(NPURegister.REG_STATUS.value)
            status |= StatusBits.STATUS_ERROR
            self.write_reg32(NPURegister.REG_STATUS.value, status)
            return False
        
        # Set busy status
        status = self.read_reg32(NPURegister.REG_STATUS.value)
        status |= StatusBits.STATUS_BUSY
        status &= ~StatusBits.STATUS_EOG
        self.write_reg32(NPURegister.REG_STATUS.value, status)
        
        self.inference_active = True
        self.telemetry.last_inference_start = time.time()
        
        return True
    
    def read_status(self) -> int:
        """Read status register"""
        return self.read_reg32(NPURegister.REG_STATUS.value)
    
    def is_busy(self) -> bool:
        """Check if inference is in progress"""
        return bool(self.read_status() & StatusBits.STATUS_BUSY)
    
    def token_available(self) -> bool:
        """Check if token is available"""
        return bool(self.read_status() & StatusBits.STATUS_TOKEN_READY)
    
    def read_token(self) -> int:
        """Read output token"""
        token = self.read_reg32(NPURegister.REG_TOKEN_OUT.value)
        # Clear token ready flag
        status = self.read_reg32(NPURegister.REG_STATUS.value)
        status &= ~StatusBits.STATUS_TOKEN_READY
        self.write_reg32(NPURegister.REG_STATUS.value, status)
        return token
    
    def has_error(self) -> bool:
        """Check for error condition"""
        return bool(self.read_status() & StatusBits.STATUS_ERROR)
    
    def get_error_code(self) -> int:
        """Get error code"""
        return self.read_reg32(NPURegister.REG_ERROR_CODE.value)
    
    def reset_device(self) -> bool:
        """Reset device state"""
        self.write_reg32(NPURegister.REG_CMD.value, CommandBits.CMD_RESET)
        self.initialize()
        self.inference_active = False
        return True
    
    def infer(self, prompt: str, seq_cfg: LlamaSequenceConfig) -> str:
        """
        High-level inference API.
        
        Performs complete inference cycle and returns generated text.
        """
        # Configure inference
        self.configure_inference(0, len(prompt), seq_cfg)
        self.start_inference()
        
        # Stub completion
        completion = f"[NPU INFERENCE] n_predict={seq_cfg.n_predict}\n"
        completion += f"Prompt: {prompt[:50]}...\n"
        completion += f"Response: (GGUF runtime integration pending)\n"
        
        # Update telemetry
        self.telemetry.last_inference_end = time.time()
        self.telemetry.total_prompts += 1
        self.telemetry.last_prompt_tokens = len(prompt.split())
        self.telemetry.last_completion_tokens = seq_cfg.n_predict
        self.telemetry.total_tokens_generated += seq_cfg.n_predict
        
        # Calculate tokens/sec
        elapsed = self.telemetry.last_inference_end - self.telemetry.last_inference_start
        if elapsed > 0:
            self.telemetry.tokens_per_second = seq_cfg.n_predict / elapsed
        
        # Update status
        status = self.read_reg32(NPURegister.REG_STATUS.value)
        status &= ~StatusBits.STATUS_BUSY
        status |= StatusBits.STATUS_EOG
        self.write_reg32(NPURegister.REG_STATUS.value, status)
        
        self.inference_active = False
        
        return completion
    
    async def infer_streaming(self, prompt: str, seq_cfg: LlamaSequenceConfig,
                             on_token: Callable[[str, int, bool], None]) -> bool:
        """
        Streaming inference with token callbacks.
        
        Calls on_token(token_text, token_id, is_last) for each generated token.
        """
        self.configure_inference(0, len(prompt), seq_cfg)
        self.start_inference()
        
        # Simulate token streaming
        words = ["The", "ontogenesis", "engine", "is", "initializing", 
                 "cognitive", "pathways", "for", "self-actualization", "."]
        
        for i, word in enumerate(words[:seq_cfg.n_predict]):
            is_last = (i == len(words) - 1) or (i == seq_cfg.n_predict - 1)
            on_token(word + " ", i, is_last)
            await asyncio.sleep(0.05)  # Simulate inference time
            
            if is_last:
                break
        
        # Update status
        status = self.read_reg32(NPURegister.REG_STATUS.value)
        status &= ~StatusBits.STATUS_BUSY
        status |= StatusBits.STATUS_EOG
        self.write_reg32(NPURegister.REG_STATUS.value, status)
        
        self.inference_active = False
        return True
    
    def get_device_status_string(self) -> str:
        """Get human-readable device status"""
        status = self.read_status()
        flags = []
        
        if status & StatusBits.STATUS_BUSY:
            flags.append("BUSY")
        if status & StatusBits.STATUS_EOG:
            flags.append("EOG")
        if status & StatusBits.STATUS_ERROR:
            flags.append("ERROR")
        if status & StatusBits.STATUS_MODEL_READY:
            flags.append("MODEL_READY")
        if status & StatusBits.STATUS_TOKEN_READY:
            flags.append("TOKEN_READY")
        if not flags:
            flags.append("IDLE")
        
        return f"NPU Status: {' | '.join(flags)}"
    
    def get_hardware_diagnostics(self) -> str:
        """Get detailed hardware diagnostics"""
        return f"""
╔══════════════════════════ NPU DIAGNOSTICS ══════════════════════════╗
║                                                                      ║
║  Model: {self.model_config.model_name:<40}         ║
║  Status: {self.get_device_status_string():<38}         ║
║                                                                      ║
║  REGISTERS:                                                          ║
║  ├─ REG_CMD:         0x{self.read_reg32(NPURegister.REG_CMD.value):08X}                           ║
║  ├─ REG_STATUS:      0x{self.read_reg32(NPURegister.REG_STATUS.value):08X}                           ║
║  ├─ REG_PROMPT_ADDR: 0x{self.read_reg32(NPURegister.REG_PROMPT_ADDR.value):08X}                           ║
║  ├─ REG_PROMPT_LEN:  0x{self.read_reg32(NPURegister.REG_PROMPT_LEN.value):08X}                           ║
║  ├─ REG_N_PREDICT:   0x{self.read_reg32(NPURegister.REG_N_PREDICT.value):08X}                           ║
║  ├─ REG_ERROR_CODE:  0x{self.read_reg32(NPURegister.REG_ERROR_CODE.value):08X}                           ║
║  └─ REG_MODEL_ID:    0x{self.read_reg32(NPURegister.REG_MODEL_ID.value):08X}                           ║
║                                                                      ║
║  TELEMETRY:                                                          ║
║  ├─ Tokens/sec:      {self.telemetry.tokens_per_second:>10.2f}                           ║
║  ├─ Total tokens:    {self.telemetry.total_tokens_generated:>10}                           ║
║  ├─ Total prompts:   {self.telemetry.total_prompts:>10}                           ║
║  └─ Avg inference:   {self.telemetry.avg_inference_time*1000:>10.2f} ms                      ║
║                                                                      ║
╚══════════════════════════════════════════════════════════════════════╝
"""
    
    def run_self_test(self) -> bool:
        """Run device self-test"""
        print("[NPU] Running self-test...")
        
        # Test 1: Register read/write
        test_value = 0x12345678
        self.write_reg32(NPURegister.REG_MODEL_ID.value, test_value)
        if self.read_reg32(NPURegister.REG_MODEL_ID.value) != test_value:
            print("[NPU] FAIL: Register read/write test")
            return False
        print("[NPU] PASS: Register read/write test")
        
        # Test 2: Status flags
        self.write_reg32(NPURegister.REG_STATUS.value, StatusBits.STATUS_IDLE)
        if self.is_busy():
            print("[NPU] FAIL: Status flags test")
            return False
        print("[NPU] PASS: Status flags test")
        
        # Test 3: Reset
        if not self.reset_device():
            print("[NPU] FAIL: Reset test")
            return False
        print("[NPU] PASS: Reset test")
        
        print("[NPU] Self-test complete: ALL TESTS PASSED")
        return True
    
    def get_telemetry(self) -> LlamaTelemetry:
        """Get telemetry data"""
        return self.telemetry
    
    # Entelechy integration
    def get_actualization_score(self) -> float:
        """Get actualization score from attached genome"""
        if self.genome:
            return self.genome.actualization_level
        return 0.0
    
    def get_completeness_score(self) -> float:
        """Get implementation completeness score"""
        # Based on implemented features vs planned features
        implemented = [
            self.model_loaded,
            self.pcb is not None,
            True,  # Register interface
            True,  # Status management
            True,  # Telemetry
        ]
        return sum(implemented) / len(implemented)


# =============================================================================
# NPU FACTORY
# =============================================================================

class NPUFactory:
    """Factory for creating and managing NPU instances"""
    
    @staticmethod
    def create_npu(genome: Optional[Genome] = None) -> LlamaCoprocessorDriver:
        """Create a new NPU instance"""
        pcb = VirtualPCB()
        npu = LlamaCoprocessorDriver()
        
        pcb.attach_driver(npu)
        npu.initialize()
        
        if genome:
            npu.set_genome(genome)
        
        return npu
    
    @staticmethod
    def create_configured_npu(model_path: str, model_name: str,
                             n_ctx: int = 4096) -> LlamaCoprocessorDriver:
        """Create a configured NPU instance"""
        npu = NPUFactory.create_npu()
        
        config = LlamaModelConfig(
            model_path=model_path,
            model_name=model_name,
            n_ctx=n_ctx
        )
        npu.set_model_config(config)
        
        return npu
