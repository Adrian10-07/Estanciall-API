import pandas as pd
from app.services.parser_core import BaseProcessor, parse_forti_csv
from app.models import AnalysisResponse, MetricCard, ChartPoint, DataTable

class ThreatController:
    """Controlador responsable de procesar reportes de amenazas"""
    
    def process(self, file_content: bytes) -> AnalysisResponse:
        """Procesa un archivo CSV de amenazas"""
        dfs = parse_forti_csv(file_content)
        
        # Obtener dataframe completo
        full_df = self._get_full_dataframe(dfs)
        
        if full_df is None or full_df.empty:
            return AnalysisResponse(
                file_type_detected="Threat Report (Empty)",
                processed_successfully=False,
                summary_metrics=[],
                charts={}
            )

        # Generar métricas y gráficos
        summary_metrics = self._generate_metrics(full_df)
        charts = self._generate_charts(full_df)

        return AnalysisResponse(
            file_type_detected="Threat Intelligence Report",
            processed_successfully=True,
            summary_metrics=summary_metrics,
            charts=charts
        )

    def _get_full_dataframe(self, dfs: dict) -> pd.DataFrame | None:
        """Obtiene y concatena todos los dataframes relevantes"""
        df_list = [df for k, df in dfs.items() if 'Threat Level' in df.columns]
        
        if not df_list:
            return None
        
        return pd.concat(df_list)

    def _generate_metrics(self, full_df: pd.DataFrame) -> list:
        critical_count = full_df[full_df['Threat Level'] == 'Critical'].shape[0]
        
        return [
            MetricCard(title="Amenazas Críticas", value=critical_count),
            MetricCard(title="Total Incidentes Detectados", value=len(full_df))
        ]

    def _generate_charts(self, full_df: pd.DataFrame) -> dict:
        severity_counts = full_df['Threat Level'].value_counts().reset_index()
        chart_severity = [
            ChartPoint(label=row['Threat Level'], value=row['count']) 
            for _, row in severity_counts.iterrows()
        ]
        
        return {"severity_distribution": chart_severity}