import pandas as pd
from app.services.parser_core import BaseProcessor, parse_forti_csv
from app.models import AnalysisResponse, MetricCard, ChartPoint, DataTable


class VPNController:
    """Controlador responsable de procesar reportes VPN"""
    
    def process(self, file_content: bytes) -> AnalysisResponse:
        """Procesa un archivo CSV de VPN"""
        dfs = parse_forti_csv(file_content)
        
        # Buscar la tabla principal
        main_df = self._get_main_dataframe(dfs)
        
        if main_df is None:
            return AnalysisResponse(
                file_type_detected="VPN Report (Unknown Structure)",
                processed_successfully=False,
                summary_metrics=[],
                charts={}
            )

        # Generar métricas y gráficos
        summary_metrics = self._generate_metrics(main_df)
        charts = self._generate_charts(main_df)
        detailed_data = self._generate_detailed_data(main_df)

        return AnalysisResponse(
            file_type_detected="VPN Report",
            processed_successfully=True,
            summary_metrics=summary_metrics,
            charts=charts,
            detailed_data=detailed_data
        )

    def _get_main_dataframe(self, dfs: dict) -> pd.DataFrame | None:
        """Obtiene el dataframe principal buscando columnas específicas"""
        for key, df in dfs.items():
            if 'User' in df.columns and 'Duration' in df.columns:
                return df
        return None

    def _generate_metrics(self, main_df: pd.DataFrame) -> list:
        """Genera las métricas del reporte VPN"""
        total_connections = main_df['# of Connections'].sum() if '# of Connections' in main_df else 0
        unique_users = main_df['User'].nunique()

        return [
            MetricCard(title="Total Usuarios Únicos", value=unique_users),
            MetricCard(title="Total Conexiones", value=int(total_connections))
        ]

    def _generate_charts(self, main_df: pd.DataFrame) -> dict:
        """Genera los gráficos del reporte VPN"""
        top_users = main_df.groupby('User')['# of Connections'].sum().nlargest(5).reset_index()
        chart_data = [
            ChartPoint(label=row['User'], value=row['# of Connections']) 
            for _, row in top_users.iterrows()
        ]
        
        return {"top_users_connections": chart_data}

    def _generate_detailed_data(self, main_df: pd.DataFrame) -> DataTable:
        """Genera la tabla de datos detallados"""
        return DataTable(
            headers=list(main_df.columns),
            rows=main_df.head(10).to_dict(orient='records')
        )