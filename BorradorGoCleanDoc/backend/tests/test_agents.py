import pytest
import pandas as pd
import asyncio
from app.agents.validator_agent import ValidatorAgent
from app.agents.deduplicator_agent import DeduplicatorAgent
from app.agents.normalizer_agent import NormalizerAgent
from app.agents.anomaly_agent import AnomalyDetectorAgent
from app.agents.profiler_agent import ProfilerAgent

@pytest.fixture
def sample_data():
    """Fixture con datos de prueba"""
    return pd.DataFrame({
        'name': ['John Doe', 'jane smith', 'John Doe', None],
        'email': ['john@example.com', 'jane@example.com', 'john@example.com', 'test@test.com'],
        'age': [30, 25, 30, 200],
        'salary': [50000, 60000, 50000, 75000],
        'date_joined': ['2020-01-15', '2021-06-20', '2020-01-15', '2022-03-10']
    })

@pytest.mark.asyncio
async def test_validator_agent(sample_data):
    """Prueba ValidatorAgent"""
    agent = ValidatorAgent()
    result = await agent.execute(sample_data)
    
    assert result.status == "success"
    assert result.records_processed == 4
    assert result.stats['validity_percentage'] < 100  # Hay valores nulos
    assert 'column_types' in result.stats

@pytest.mark.asyncio
async def test_deduplicator_agent(sample_data):
    """Prueba DeduplicatorAgent"""
    agent = DeduplicatorAgent()
    result = await agent.execute(sample_data)
    
    assert result.status == "success"
    assert result.stats['exact_duplicates_found'] > 0
    assert result.stats['total_removed'] > 0
    assert result.output_data is not None

@pytest.mark.asyncio
async def test_normalizer_agent(sample_data):
    """Prueba NormalizerAgent"""
    agent = NormalizerAgent()
    config = {'date_columns': ['date_joined']}
    result = await agent.execute(sample_data, config)
    
    assert result.status == "success"
    assert result.stats['fields_normalized'] > 0

@pytest.mark.asyncio
async def test_anomaly_detector_agent(sample_data):
    """Prueba AnomalyDetectorAgent"""
    agent = AnomalyDetectorAgent()
    result = await agent.execute(sample_data)
    
    assert result.status == "success"
    # Debe detectar la edad 200 como anomalía
    assert result.stats['anomalies_detected'] > 0

@pytest.mark.asyncio
async def test_profiler_agent(sample_data):
    """Prueba ProfilerAgent"""
    agent = ProfilerAgent()
    result = await agent.execute(sample_data)
    
    assert result.status == "success"
    assert 'data_quality_score' in result.stats
    assert 0 <= result.stats['data_quality_score'] <= 100
