"""Hydroponic system behavior."""

from __future__ import annotations

from pyfarm.crops.registry import CultivarRegistry
from pyfarm.hydroponics.calculator import HydroCalculator
from pyfarm.hydroponics.models import (
    HydroSetpoint,
    HydroSystemType,
    ReservoirSnapshot,
)
from pyfarm.water.models import WaterQualityTarget

_SYSTEM_INTERVALS: dict[HydroSystemType, int | None] = {
    HydroSystemType.NFT: None,
    HydroSystemType.DWC: None,
    HydroSystemType.KRATKY: None,
    HydroSystemType.EBB_FLOW: 30,
    HydroSystemType.AEROPONICS: 5,
}


class HydroBehavior:

    def __init__(self, registry: CultivarRegistry):
        self.registry = registry
        self.calculator = HydroCalculator()

    async def compute_setpoint(
        self,
        cultivar_id: str,
        stage_index: int,
        system: HydroSystemType,
    ) -> HydroSetpoint:
        """Compute hydroponic setpoint for given cultivar and stage."""
        cultivar = await self.registry.get_cultivar(cultivar_id)
        if not cultivar:
            raise ValueError(f"Cultivar {cultivar_id} not found")

        if stage_index >= len(cultivar.phenophases):
            raise ValueError(f"Stage index {stage_index} out of range")

        phase = cultivar.phenophases[stage_index]
        temp = (phase.temperature.min + phase.temperature.max) / 2

        ec = 1.8
        if cultivar.optimal_ec is not None:
            ec = (cultivar.optimal_ec.min + cultivar.optimal_ec.max) / 2

        ph = 6.0
        if cultivar.optimal_ph is not None:
            ph = (cultivar.optimal_ph.min + cultivar.optimal_ph.max) / 2

        return HydroSetpoint(
            ec_ms_cm=round(ec, 2),
            ph=round(ph, 2),
            do_mg_l=self.calculator.do_saturation(temp),
            temp_c=round(temp, 1),
            recirculation_interval_min=_SYSTEM_INTERVALS.get(system),
        )

    async def validate_reservoir(
        self,
        snapshot: ReservoirSnapshot,
        setpoint: HydroSetpoint,
    ) -> list[str]:
        """Return warnings when reservoir is out of spec."""
        warnings: list[str] = []
        if abs(snapshot.ec_ms_cm - setpoint.ec_ms_cm) > 0.3:
            warnings.append(
                f"EC drift: {snapshot.ec_ms_cm:.2f} vs target {setpoint.ec_ms_cm:.2f}"
            )
        if abs(snapshot.ph - setpoint.ph) > 0.3:
            warnings.append(
                f"pH drift: {snapshot.ph:.2f} vs target {setpoint.ph:.2f}"
            )
        if snapshot.do_mg_l < 5.0:
            warnings.append(f"Low dissolved oxygen: {snapshot.do_mg_l:.1f} mg/L")
        if snapshot.temp_c > setpoint.temp_c + 3:
            warnings.append(f"High reservoir temp: {snapshot.temp_c:.1f}°C")
        return warnings

    def source_water_target(self) -> WaterQualityTarget:
        """Return the recommended pre-reservoir water quality target."""
        return WaterQualityTarget(tds_ppm=50, ph_min=5.8, ph_max=6.5)
