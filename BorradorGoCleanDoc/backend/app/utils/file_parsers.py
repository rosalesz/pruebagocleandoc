import pandas as pd
import json
from pathlib import Path
from typing import Union
import logging

logger = logging.getLogger(__name__)

class FileParser:
    """Parser universal de archivos de datos"""
    
    @staticmethod
    def parse_file(file_path: str, file_format: str) -> pd.DataFrame:
        """
        Parsea un archivo y retorna DataFrame
        
        Args:
            file_path: Ruta del archivo
            file_format: Formato (csv, json, excel, parquet)
            
        Returns:
            DataFrame con los datos
        """
        try:
            if file_format.lower() == 'csv':
                return pd.read_csv(file_path, encoding='utf-8', on_bad_lines='skip')
            
            elif file_format.lower() == 'json':
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                return pd.DataFrame(data)
            
            elif file_format.lower() == 'excel':
                return pd.read_excel(file_path)
            
            elif file_format.lower() == 'parquet':
                return pd.read_parquet(file_path)
            
            else:
                raise ValueError(f"Formato no soportado: {file_format}")
        
        except Exception as e:
            logger.error(f"Error parseando archivo: {str(e)}")
            raise
    
    @staticmethod
    def detect_format(filename: str) -> str:
        """Detecta formato basado en extensión"""
        ext = Path(filename).suffix.lower()
        format_map = {
            '.csv': 'csv',
            '.json': 'json',
            '.xlsx': 'excel',
            '.xls': 'excel',
            '.parquet': 'parquet',
            '.pq': 'parquet'
        }
        return format_map.get(ext, 'csv')
