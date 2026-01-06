from pydantic import BaseModel
from typing import List, Dict, Any, Optional

# Modelo para un punto de datos en una gráfica
class ChartPoint(BaseModel):
    label: str
    value: float | int

# Modelo para métricas generales (tarjetas en el dashboard)
class MetricCard(BaseModel):
    title: str
    value: str | float | int
    unit: Optional[str] = None

# Modelo para una tabla de datos procesada
class DataTable(BaseModel):
    headers: List[str]
    rows: List[Dict[str, Any]]

# Respuesta final unificada
class AnalysisResponse(BaseModel):
    file_type_detected: str
    processed_successfully: bool
    summary_metrics: List[MetricCard]
    charts: Dict[str, List[ChartPoint]] 
    detailed_data: Optional[DataTable] = None