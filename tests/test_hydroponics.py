"""Smoke tests for pyfarm-hydroponics."""

import pytest

from pyfarm.crops import MemoryRegistry
from pyfarm.hydroponics import (
    HydroBehavior,
    HydroCalculator,
    HydroSetpoint,
    HydroSystemType,
    ReservoirSnapshot,
    ReservoirSpec,
)


def test_reservoir_spec_validation():
    with pytest.raises(ValueError):
        ReservoirSpec(volume_l=0)


def test_hydro_setpoint_validation():
    with pytest.raises(ValueError):
        HydroSetpoint(ec_ms_cm=0.05)
    with pytest.raises(ValueError):
        HydroSetpoint(ph=3.0)


def test_top_up_volume():
    r = ReservoirSpec(volume_l=100, top_up_volume_l=20)
    assert HydroCalculator.top_up_volume(r, 15) == 15.0


def test_top_up_capped():
    r = ReservoirSpec(volume_l=100, top_up_volume_l=10)
    assert HydroCalculator.top_up_volume(r, 20) == 10.0


def test_ec_drift_correction():
    ml = HydroCalculator.ec_drift_correction(1.0, 1.8, 100)
    assert ml == pytest.approx(400.0)


def test_ec_no_correction_needed():
    assert HydroCalculator.ec_drift_correction(1.8, 1.8, 100) == 0.0


def test_do_saturation():
    do = HydroCalculator.do_saturation(20.0)
    assert 8.0 < do < 12.0


@pytest.mark.asyncio
async def test_compute_setpoint_nft():
    registry = MemoryRegistry()
    behavior = HydroBehavior(registry)
    setpoint = await behavior.compute_setpoint("radish-microgreen", 0, HydroSystemType.NFT)
    assert isinstance(setpoint, HydroSetpoint)
    assert setpoint.ec_ms_cm > 0
    assert setpoint.recirculation_interval_min is None


@pytest.mark.asyncio
async def test_compute_setpoint_ebb_flow():
    registry = MemoryRegistry()
    behavior = HydroBehavior(registry)
    setpoint = await behavior.compute_setpoint("radish-microgreen", 0, HydroSystemType.EBB_FLOW)
    assert setpoint.recirculation_interval_min == 30


@pytest.mark.asyncio
async def test_validate_reservoir_ok():
    registry = MemoryRegistry()
    behavior = HydroBehavior(registry)
    setpoint = HydroSetpoint(ec_ms_cm=1.8, ph=6.0, do_mg_l=8.0, temp_c=20.0)
    snapshot = ReservoirSnapshot(ec_ms_cm=1.8, ph=6.0, do_mg_l=8.5, temp_c=20.0)
    warnings = await behavior.validate_reservoir(snapshot, setpoint)
    assert warnings == []


@pytest.mark.asyncio
async def test_validate_reservoir_drift():
    registry = MemoryRegistry()
    behavior = HydroBehavior(registry)
    setpoint = HydroSetpoint(ec_ms_cm=1.8, ph=6.0, do_mg_l=8.0, temp_c=20.0)
    snapshot = ReservoirSnapshot(ec_ms_cm=2.5, ph=7.0, do_mg_l=3.0, temp_c=20.0)
    warnings = await behavior.validate_reservoir(snapshot, setpoint)
    assert len(warnings) >= 3


@pytest.mark.asyncio
async def test_missing_cultivar():
    registry = MemoryRegistry()
    behavior = HydroBehavior(registry)
    with pytest.raises(ValueError):
        await behavior.compute_setpoint("nonexistent", 0, HydroSystemType.DWC)
