"""Data models for hydroponics."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional


class HydroSystemType(str, Enum):
    NFT = "nft"
    DWC = "dwc"
    KRATKY = "kratky"
    EBB_FLOW = "ebb_flow"
    AEROPONICS = "aeroponics"


@dataclass
class ReservoirSpec:
    volume_l: float = 100.0
    top_up_volume_l: float = 10.0
    recirculating: bool = True

    def __post_init__(self):
        if self.volume_l <= 0:
            raise ValueError("volume_l must be positive")
        if self.top_up_volume_l < 0:
            raise ValueError("top_up_volume_l must be non-negative")


@dataclass
class HydroSetpoint:
    ec_ms_cm: float = 1.8
    ph: float = 6.0
    do_mg_l: float = 8.0
    temp_c: float = 20.0
    recirculation_interval_min: Optional[int] = None

    def __post_init__(self):
        if not 0.1 <= self.ec_ms_cm <= 5.0:
            raise ValueError("ec_ms_cm out of range (0.1-5.0)")
        if not 4.5 <= self.ph <= 8.0:
            raise ValueError("ph out of range (4.5-8.0)")
        if self.do_mg_l < 0:
            raise ValueError("do_mg_l must be non-negative")
        if not 0 <= self.temp_c <= 35:
            raise ValueError("temp_c out of range (0-35)")


@dataclass
class ReservoirSnapshot:
    timestamp: datetime = field(default_factory=datetime.utcnow)
    ec_ms_cm: float = 0.0
    ph: float = 7.0
    do_mg_l: float = 0.0
    temp_c: float = 20.0
    volume_l: float = 0.0
