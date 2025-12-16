from app.agents.base_agent import BaseAgent, AgentResult
from typing import Dict, Any
import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class AnomalyDetectorAgent(BaseAgent):
    """Detector de anomalías y outliers"""
    
    def __init__(self):
        super().__init__("anomaly_detector")
    
    async def execute(self, data: pd.DataFrame, config: Dict[str, Any] = None) -> AgentResult:
        start_time = datetime.utcnow()
        
        try:
            initial_rows = len(data)
            data_with_anomalies = data.copy()
            config = config or {}
            
            anomalies_detected = 0
            anomaly_details = {
                'statistical': 0,
                'business_logic': 0,
                'pattern_based': 0
            }
            
            # 1. Detección de outliers estadísticos (IQR)
            numeric_cols = data.select_dtypes(include=[np.number]).columns
            data_with_anomalies['_anomaly_score'] = 0
            
            for col in numeric_cols:
                Q1 = data[col].quantile(0.25)
                Q3 = data[col].quantile(0.75)
                IQR = Q3 - Q1
                
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                
                outliers = (data[col] < lower_bound) | (data[col] > upper_bound)
                anomaly_details['statistical'] += outliers.sum()
                data_with_anomalies.loc[outliers, '_anomaly_score'] += 1
            
            # 2. Detección de anomalías por lógica de negocio
            business_rules = config.get('business_rules', {})
            for rule_name, rule_func in business_rules.items():
                try:
                    mask = rule_func(data)
                    anomaly_details['business_logic'] += mask.sum()
                    data_with_anomalies.loc[mask, '_anomaly_score'] += 1
                except Exception as e:
                    logger.warning(f"Error en regla {rule_name}: {str(e)}")
            
            # 3. Detección de patrones (Isolation Forest) - solo si hay suficientes filas numéricas
            if len(numeric_cols) > 0 and len(data) > 10:
                try:
                    X = data[numeric_cols].fillna(data[numeric_cols].mean()).values
                    iso_forest = IsolationForest(contamination=0.1, random_state=42)
                    anomaly_preds = iso_forest.fit_predict(X)
                    pattern_anomalies = (anomaly_preds == -1).sum()
                    anomaly_details['pattern_based'] = pattern_anomalies
                    
                    mask = anomaly_preds == -1
                    data_with_anomalies.loc[mask, '_anomaly_score'] += 1
                except Exception as e:
                    logger.warning(f"Error en Isolation Forest: {str(e)}")
            
            anomalies_detected = (data_with_anomalies['_anomaly_score'] > 0).sum()
            anomaly_percentage = (anomalies_detected / initial_rows) * 100 if initial_rows > 0 else 0
            
            stats = {
                'rows_processed': initial_rows,
                'anomalies_detected': int(anomalies_detected),
                'anomaly_percentage': round(anomaly_percentage, 2),
                'statistical_anomalies': int(anomaly_details['statistical']),
                'business_logic_anomalies': int(anomaly_details['business_logic']),
                'pattern_anomalies': int(anomaly_details['pattern_based'])
            }
            
            # No eliminar anomalías, solo marcarlas
            data_with_anomalies = data_with_anomalies.drop(columns=['_anomaly_score'])
            
            duration = self._get_execution_time(start_time)
            
            return AgentResult(
                agent_name=self.name,
                status="success",
                duration_seconds=duration,
                records_processed=initial_rows,
                stats=stats,
                output_data=data_with_anomalies
            )
        
        except Exception as e:
            logger.error(f"Error en AnomalyDetectorAgent: {str(e)}")
            duration = self._get_execution_time(start_time)
            
            return AgentResult(
                agent_name=self.name,
                status="error",
                duration_seconds=duration,
                records_processed=0,
                error_message=str(e)
            )
