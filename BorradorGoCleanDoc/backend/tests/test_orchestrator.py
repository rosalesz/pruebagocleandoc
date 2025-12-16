import pytest
import pandas as pd
import asyncio
from app.agents.orchestrator import AgentOrchestrator

@pytest.fixture
def sample_data():
    """Fixture con datos de prueba más realistas"""
    return pd.DataFrame({
        'name': ['John Doe', 'jane smith', 'John Doe', 'Bob Johnson', None],
        'email': ['john@example.com', 'jane@example.com', 'john@example.com', 'bob@test.com', 'invalid'],
        'age': [30, 25, 30, 200, 35],
        'salary': [50000.50, 60000.75, 50000.50, 75000.00, 80000.00],
        'date_joined': ['2020-01-15', '2021-06-20', '2020-01-15', '2022-03-10', '2023-01-01']
    })

@pytest.mark.asyncio
async def test_orchestrator_full_pipeline(sample_data):
    """Prueba pipeline completo de orquestador"""
    orchestrator = AgentOrchestrator()
    
    result = await orchestrator.execute_pipeline(sample_data)
    
    assert result['success'] == True
    assert result['total_duration_seconds'] > 0
    assert result['final_record_count'] >= 0
    assert len(result['agent_results']) == 7
    assert all(r['status'] in ['success', 'error'] for r in result['agent_results'].values())

@pytest.mark.asyncio
async def test_orchestrator_with_callback(sample_data):
    """Prueba callback de progreso del orquestador"""
    orchestrator = AgentOrchestrator()
    events = []
    
    async def progress_callback(event):
        events.append(event)
    
    result = await orchestrator.execute_pipeline(sample_data, progress_callback=progress_callback)
    
    assert len(events) > 0
    event_types = [e['type'] for e in events]
    assert 'agent_started' in event_types
    assert 'agent_completed' in event_types
    assert 'pipeline_completed' in event_types

@pytest.mark.asyncio
async def test_orchestrator_with_empty_data():
    """Prueba orquestador con datos vacíos"""
    orchestrator = AgentOrchestrator()
    empty_df = pd.DataFrame()
    
    result = await orchestrator.execute_pipeline(empty_df)
    
    # Debe manejar gracefully
    assert result is not None
