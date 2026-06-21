"""Hydroponic calculations."""

from __future__ import annotations

from pyfarm.hydroponics.models import ReservoirSpec


class HydroCalculator:

    @staticmethod
    def top_up_volume(
        reservoir: ReservoirSpec,
        consumption_rate_l_per_day: float,
    ) -> float:
        """Litres to top up daily (capped at reservoir top_up_volume_l)."""
        return max(0.0, min(consumption_rate_l_per_day, reservoir.top_up_volume_l))

    @staticmethod
    def ec_drift_correction(
        current_ec: float,
        target_ec: float,
        volume_l: float,
    ) -> float:
        """ml of A+B concentrate to add to correct EC drift (assumes 0.2 mS/cm per ml/L)."""
        if current_ec >= target_ec:
            return 0.0
        delta_ec = target_ec - current_ec
        ml_per_l = delta_ec / 0.2
        return round(ml_per_l * volume_l, 2)

    @staticmethod
    def do_saturation(temp_c: float) -> float:
        """Dissolved oxygen saturation (mg/L) at sea level."""
        return round(
            14.62 - 0.3898 * temp_c + 0.006969 * temp_c ** 2 - 0.00005896 * temp_c ** 3,
            2,
        )
