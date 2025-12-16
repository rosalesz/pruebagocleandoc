from typing import Dict, Any

def calculate_roi(
    records_count: int,
    data_quality_score: float,
    processing_time_seconds: float,
    manual_cost_per_hour: float = 50
) -> Dict[str, Any]:
    """
    Calcula ROI del procesamiento
    
    Args:
        records_count: Total de registros
        data_quality_score: Score de calidad (0-100)
        processing_time_seconds: Tiempo de procesamiento
        manual_cost_per_hour: Costo por hora de procesamiento manual
        
    Returns:
        Dict con métricas de ROI
    """
    
    # Estimación de tiempo manual (40 segundos por 1000 registros)
    estimated_manual_hours = (records_count / 1000) * 0.67
    estimated_manual_cost = estimated_manual_hours * manual_cost_per_hour
    
    # Costo GoCleanDoc
    goclean_cost = records_count * 0.0005  # $0.0005 por registro
    
    # Ahorro
    savings_usd = estimated_manual_cost - goclean_cost
    roi_multiplier = savings_usd / goclean_cost if goclean_cost > 0 else 0
    
    # Tiempo ahorrado
    processing_hours = processing_time_seconds / 3600
    time_saved_hours = estimated_manual_hours - processing_hours
    time_saved_percentage = (time_saved_hours / estimated_manual_hours * 100) if estimated_manual_hours > 0 else 0
    
    return {
        'time_manual_processing_hours': round(estimated_manual_hours, 2),
        'time_saved_hours': round(max(0, time_saved_hours), 2),
        'time_saved_percentage': round(max(0, time_saved_percentage), 2),
        'cost_manual_processing_usd': round(estimated_manual_cost, 2),
        'cost_goclean_usd': round(goclean_cost, 2),
        'savings_usd': round(max(0, savings_usd), 2),
        'roi_multiplier': round(max(0, roi_multiplier), 2),
        'quality_improvement': round(data_quality_score - 50, 2)  # Asumiendo 50% sin GoCleanDoc
    }
