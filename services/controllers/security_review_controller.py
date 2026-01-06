import pandas as pd
from app.services.parser_core import BaseProcessor, parse_forti_csv
from app.models import AnalysisResponse, MetricCard, ChartPoint

class SecurityReviewController:
    """Controlador responsable de procesar reportes de Security Review"""
    
    def process(self, file_content: bytes) -> AnalysisResponse:
        """Procesa un archivo CSV de Security Review"""
        dfs = parse_forti_csv(file_content)
        
        # Procesar amenazas
        total_threats, threat_charts = self._process_threats_detection(dfs)
        
        # Procesar categorías web
        web_charts, primary_category = self._process_web_categories(dfs)
        
        return AnalysisResponse(
            file_type_detected="360 Security Review",
            processed_successfully=True,
            summary_metrics=[
                MetricCard(title="Amenazas Totales Detectadas", value=int(total_threats)),
                MetricCard(title="Categoría Web Principal", value=primary_category)
            ],
            charts={
                "threat_categories": threat_charts,
                "web_categories": web_charts
            }
        )

    def _process_threats_detection(self, dfs: Dict) -> tuple:
        """Procesa la detección de amenazas"""
        threats_key = next((k for k in dfs.keys() if 'Threats Detection' in k), None)
        total_threats = 0
        threat_charts = []
        
        if threats_key:
            df = dfs[threats_key]
            if 'Threats' in df.columns:
                df['Threats_Clean'] = pd.to_numeric(
                    df['Threats'].astype(str).str.replace(',', '').str.strip(),
                    errors='coerce'
                ).fillna(0)
                
                total_threats = df['Threats_Clean'].sum()
                threat_charts = [
                    ChartPoint(label=str(idx), value=float(val)) 
                    for idx, val in zip(df.index, df['Threats_Clean'])
                ]
        
        return total_threats, threat_charts

    def _process_web_categories(self, dfs: Dict) -> tuple:
        """Procesa las categorías web"""
        web_key = next((k for k in dfs.keys() if 'Web Categories' in k), None)
        web_charts = []
        primary_category = "N/A"
        
        if web_key:
            df_web = dfs[web_key]
            if 'Webfilter URL' in df_web.columns:
                web_charts = [
                    ChartPoint(label=str(row['Webfilter URL']), value=float(str(row['Count']).replace(',', '')))
                    for _, row in df_web.head(5).iterrows()
                ]
                
                if web_charts:
                    primary_category = web_charts[0].label
        
        return web_charts, primary_category