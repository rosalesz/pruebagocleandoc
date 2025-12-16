import pytest
from app.utils.metrics import calculate_roi

def test_calculate_roi_basic():
    """Prueba cálculo básico de ROI"""
    roi = calculate_roi(
        records_count=100000,
        data_quality_score=95,
        processing_time_seconds=30
    )
    
    assert roi['time_manual_processing_hours'] > 0
    assert roi['time_saved_hours'] > 0
    assert roi['cost_manual_processing_usd'] > 0
    assert roi['savings_usd'] > 0
    assert roi['roi_multiplier'] > 0

def test_calculate_roi_small_dataset():
    """Prueba ROI con dataset pequeño"""
    roi = calculate_roi(
        records_count=100,
        data_quality_score=80,
        processing_time_seconds=1
    )
    
    assert roi['savings_usd'] >= 0
    assert roi['roi_multiplier'] >= 0

def test_calculate_roi_large_dataset():
    """Prueba ROI con dataset grande"""
    roi = calculate_roi(
        records_count=1000000,
        data_quality_score=98,
        processing_time_seconds=300
    )
    
    # Datasets grandes deben tener ahorros significativos
    assert roi['savings_usd'] > 1000
    assert roi['roi_multiplier'] > 5

def test_calculate_roi_perfect_quality():
    """Prueba ROI con calidad perfecta"""
    roi = calculate_roi(
        records_count=100000,
        data_quality_score=100,
        processing_time_seconds=60
    )
    
    assert roi['quality_improvement'] == 50  # 100 - 50 (baseline)
