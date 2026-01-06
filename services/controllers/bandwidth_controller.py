import pandas as pd
from app.services.parser_core import BaseProcessor, parse_forti_csv
from app.models import AnalysisResponse, MetricCard, ChartPoint, DataTable
class BandwidthController:
    """Controlador responsable de procesar reportes de ancho de banda"""
    
    def process(self, file_content: bytes) -> AnalysisResponse:
        """Procesa un archivo CSV de ancho de banda"""
        dfs = parse_forti_csv(file_content)
        
        summary_metrics = []
        charts = {}

        # Procesar resumen temporal
        summary_metrics, bandwidth_chart = self._process_bandwidth_summary(dfs, summary_metrics)
        if bandwidth_chart:
            charts['bandwidth_trend'] = bandwidth_chart

        # Procesar destinos principales
        dest_chart = self._process_top_destinations(dfs)
        if dest_chart:
            charts['top_destinations'] = dest_chart

        return AnalysisResponse(
            file_type_detected="Bandwidth Report",
            processed_successfully=True,
            summary_metrics=summary_metrics,
            charts=charts
        )

    def _process_bandwidth_summary(self, dfs: dict, metrics: list) -> tuple:
        """Procesa el resumen de ancho de banda"""
        if 'Bandwidth Summary' in dfs:
            df_time = dfs['Bandwidth Summary']
            
            if 'Sent' in df_time.columns:
                total_sent = df_time['Sent'].sum()
                metrics.append(MetricCard(
                    title="Total Bytes Enviados",
                    value=float(total_sent),
                    unit="Bytes"
                ))
                
                chart_data = [
                    ChartPoint(label=str(row['Time Stamp']), value=row['Sent']) 
                    for _, row in df_time.head(20).iterrows()
                ]
                
                return metrics, chart_data
        
        return metrics, None

    def _process_top_destinations(self, dfs: dict) -> list | None:
        """Procesa los destinos principales"""
        dest_key = next((k for k in dfs.keys() if 'Top' in k and 'Destination' in k), None)
        
        if dest_key:
            df_dest = dfs[dest_key]
            return [
                ChartPoint(label=str(row.get('Hostname(or IP)', 'Unknown')), value=100)
                for _, row in df_dest.head(5).iterrows()
            ]
        
        return None