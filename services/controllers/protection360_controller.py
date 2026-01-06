from typing import Dict
import pandas as pd
from app.services.parser_core import BaseProcessor, parse_forti_csv
from app.models import AnalysisResponse, MetricCard, ChartPoint, DataTable

class Protection360Controller:
    """Controlador responsable de procesar reportes 360 Protection"""
    
    def process(self, file_content: bytes) -> AnalysisResponse:
        """Procesa un archivo CSV de FortiCare 360"""
        dfs = parse_forti_csv(file_content)
        
        # Procesar cada sección
        inventory_data = self._process_inventory(dfs)
        cpu_data = self._process_cpu_utilization(dfs)
        memory_data = self._process_memory_utilization(dfs)
        disk_data = self._process_disk_utilization(dfs)
        session_data = self._process_firewall_sessions(dfs)
        interface_data = self._process_network_interfaces(dfs)
        availability_data = self._process_availability_faults(dfs)
        interface_status_data = self._process_interface_status(dfs)

        # Combinar resultados
        summary_metrics = (
            inventory_data['metrics'] +
            cpu_data['metrics'] +
            memory_data['metrics'] +
            disk_data['metrics'] +
            session_data['metrics'] +
            interface_data['metrics'] +
            availability_data['metrics'] +
            interface_status_data['metrics']
        )

        charts = {
            **inventory_data['charts'],
            **cpu_data['charts'],
            **memory_data['charts'],
            **disk_data['charts'],
            **session_data['charts'],
            **interface_data['charts'],
            **availability_data['charts'],
            **interface_status_data['charts']
        }

        detailed_data = inventory_data['detailed_data']

        return AnalysisResponse(
            file_type_detected="360 Protection Inventory & Analytics",
            processed_successfully=True,
            summary_metrics=summary_metrics,
            charts=charts,
            detailed_data=detailed_data
        )

    def _process_inventory(self, dfs: Dict) -> Dict:
        """Procesa sección de inventario de dispositivos"""
        metrics = []
        charts = {}
        detailed_data = None
        
        inventory_key = next((k for k in dfs.keys() if 'Monitoring Inventory' in k or 'FortiCare 360' in k), None)
        
        if inventory_key:
            df = dfs[inventory_key]
            device_count = len(df)
            metrics.append(MetricCard(title="Total Dispositivos Monitoreados", value=device_count))
            
            if 'Hardware Model' in df.columns:
                model_counts = df['Hardware Model'].value_counts().reset_index()
                model_counts.columns = ['Hardware Model', 'count']
                charts['device_models'] = [
                    ChartPoint(label=str(row['Hardware Model']), value=int(row['count'])) 
                    for _, row in model_counts.iterrows()
                ]
            
            if 'Device Version' in df.columns:
                version_counts = df['Device Version'].value_counts().reset_index()
                version_counts.columns = ['Device Version', 'count']
                metrics.append(MetricCard(
                    title="Versión de Firmware Más Común",
                    value=str(version_counts.iloc[0]['Device Version']) if len(version_counts) > 0 else "N/A"
                ))
            
            display_cols = ['Device Name', 'Hardware Model', 'Monitoring Access IP', 'Device Version', 'Serial Number']
            available_cols = [col for col in display_cols if col in df.columns]
            detailed_data = DataTable(
                headers=available_cols,
                rows=df[available_cols].head(10).to_dict(orient='records')
            )
        
        return {'metrics': metrics, 'charts': charts, 'detailed_data': detailed_data}

    def _process_cpu_utilization(self, dfs: Dict) -> Dict:
        """Procesa utilización de CPU"""
        metrics = []
        charts = {}
        
        cpu_summary_key = next((k for k in dfs.keys() if 'CPU Utilization by Device' in k and 'Top 10' not in k), None)
        
        if cpu_summary_key:
            df = dfs[cpu_summary_key]
            
            if not df.empty:
                if 'Max CPU Utilization' in df.columns:
                    df['Max_CPU_Clean'] = df['Max CPU Utilization'].astype(str).str.replace('%', '').astype(float)
                    max_cpu = df['Max_CPU_Clean'].max()
                    max_cpu_device = df.loc[df['Max_CPU_Clean'].idxmax(), 'Device Name']
                    
                    metrics.append(MetricCard(title="CPU Máxima Registrada", value=f"{max_cpu}%", unit="%"))
                    metrics.append(MetricCard(title="Dispositivo con Mayor CPU", value=str(max_cpu_device)))
                
                if 'Device Name' in df.columns and 'Average CPU Utilization' in df.columns:
                    df['Avg_CPU_Clean'] = df['Average CPU Utilization'].astype(str).str.replace('%', '').astype(float)
                    charts['cpu_by_device'] = [
                        ChartPoint(label=str(row['Device Name']), value=float(row['Avg_CPU_Clean']))
                        for _, row in df.iterrows()
                    ]
                
                if 'Average CPU Utilization' in df.columns:
                    avg_cpu = df['Avg_CPU_Clean'].mean()
                    metrics.append(MetricCard(title="CPU Promedio", value=f"{avg_cpu:.2f}%", unit="%"))
        
        return {'metrics': metrics, 'charts': charts, 'detailed_data': None}

    def _process_memory_utilization(self, dfs: Dict) -> Dict:
        """Procesa utilización de memoria"""
        metrics = []
        charts = {}
        
        memory_key = next((k for k in dfs.keys() if 'Memory Utilization by Device' in k and 'Top 10' not in k), None)
        
        if memory_key:
            df = dfs[memory_key]
            
            if not df.empty:
                if 'Max Memory Utilization' in df.columns:
                    df['Max_Mem_Clean'] = df['Max Memory Utilization'].astype(str).str.replace('%', '').astype(float)
                    max_mem = df['Max_Mem_Clean'].max()
                    max_mem_device = df.loc[df['Max_Mem_Clean'].idxmax(), 'Device Name']
                    
                    metrics.append(MetricCard(title="Memoria Máxima Registrada", value=f"{max_mem}%", unit="%"))
                    metrics.append(MetricCard(title="Dispositivo con Mayor Uso de Memoria", value=str(max_mem_device)))
                
                if 'Device Name' in df.columns and 'Average Memory Utilization' in df.columns:
                    df['Avg_Mem_Clean'] = df['Average Memory Utilization'].astype(str).str.replace('%', '').astype(float)
                    charts['memory_by_device'] = [
                        ChartPoint(label=str(row['Device Name']), value=float(row['Avg_Mem_Clean']))
                        for _, row in df.iterrows()
                    ]
                
                avg_mem = df['Avg_Mem_Clean'].mean()
                metrics.append(MetricCard(title="Memoria Promedio", value=f"{avg_mem:.2f}%", unit="%"))
        
        return {'metrics': metrics, 'charts': charts, 'detailed_data': None}

    def _process_disk_utilization(self, dfs: Dict) -> Dict:
        """Procesa utilización de disco"""
        metrics = []
        charts = {}
        
        disk_key = next((k for k in dfs.keys() if 'Disk Utilization by Device' in k and 'Top 10' not in k), None)
        
        if disk_key:
            df = dfs[disk_key]
            
            if not df.empty:
                df['Max_Disk_Clean'] = pd.to_numeric(
                    df['Max Disk Utilization'].astype(str).str.replace('%', ''),
                    errors='coerce'
                ).fillna(0)
                
                if df['Max_Disk_Clean'].sum() > 0:
                    max_disk = df['Max_Disk_Clean'].max()
                    metrics.append(MetricCard(title="Disco Máximo Registrado", value=f"{max_disk}%", unit="%"))
                else:
                    metrics.append(MetricCard(title="Utilización de Disco", value="0%", unit="%"))
        
        return {'metrics': metrics, 'charts': charts, 'detailed_data': None}

    def _process_firewall_sessions(self, dfs: Dict) -> Dict:
        """Procesa sesiones de firewall"""
        metrics = []
        charts = {}
        
        session_summary_key = next((k for k in dfs.keys() if 'Firewall Session Summary' in k), None)
        
        if session_summary_key:
            df = dfs[session_summary_key]
            
            if not df.empty:
                if 'Max Firewall Session Count' in df.columns:
                    df['Max_Sessions_Clean'] = pd.to_numeric(
                        df['Max Firewall Session Count'].astype(str).str.replace(',', ''),
                        errors='coerce'
                    ).fillna(0)
                    
                    total_max_sessions = df['Max_Sessions_Clean'].sum()
                    metrics.append(MetricCard(title="Total Sesiones Máximas (Pico)", value=int(total_max_sessions)))
                    
                    charts['sessions_by_device'] = [
                        ChartPoint(label=str(row['Device Name']), value=int(row['Max_Sessions_Clean']))
                        for _, row in df.iterrows()
                    ]
                
                if 'Max Firewall Session Rate' in df.columns:
                    df['Max_Rate_Clean'] = pd.to_numeric(
                        df['Max Firewall Session Rate'].astype(str).str.replace(',', ''),
                        errors='coerce'
                    ).fillna(0)
                    
                    max_rate = df['Max_Rate_Clean'].max()
                    metrics.append(MetricCard(title="Tasa Máxima de Sesiones", value=int(max_rate), unit="sesiones/s"))
                
                if 'Average Firewall Session Count' in df.columns:
                    df['Avg_Sessions_Clean'] = pd.to_numeric(
                        df['Average Firewall Session Count'].astype(str).str.replace(',', ''),
                        errors='coerce'
                    ).fillna(0)
                    
                    avg_sessions = df['Avg_Sessions_Clean'].mean()
                    metrics.append(MetricCard(title="Sesiones Promedio", value=int(avg_sessions)))
        
        return {'metrics': metrics, 'charts': charts, 'detailed_data': None}

    def _process_network_interfaces(self, dfs: Dict) -> Dict:
        """Procesa datos de interfaces de red"""
        metrics = []
        charts = {}
        
        interface_key = next((k for k in dfs.keys() if 'Interface Summary by Device Interface' in k), None)
        
        if interface_key:
            df = dfs[interface_key]
            
            if not df.empty:
                if 'Sent Utilization' in df.columns:
                    df['Sent_Util_Clean'] = df['Sent Utilization'].astype(str).str.replace('%', '').astype(float)
                    top_sent = df.nlargest(5, 'Sent_Util_Clean')
                    
                    charts['top_interfaces_sent'] = [
                        ChartPoint(label=str(row['Device Interface']), value=float(row['Sent_Util_Clean']))
                        for _, row in top_sent.iterrows()
                    ]
                    
                    if not top_sent.empty:
                        metrics.append(MetricCard(title="Interfaz con Mayor Uso de Envío", value=str(top_sent.iloc[0]['Device Interface'])))
                
                if 'Received Utilization' in df.columns:
                    df['Recv_Util_Clean'] = df['Received Utilization'].astype(str).str.replace('%', '').astype(float)
                    top_recv = df.nlargest(5, 'Recv_Util_Clean')
                    
                    charts['top_interfaces_received'] = [
                        ChartPoint(label=str(row['Device Interface']), value=float(row['Recv_Util_Clean']))
                        for _, row in top_recv.iterrows()
                    ]
                
                if 'Sent Bit Rate (kbps)' in df.columns:
                    df['Sent_Rate_Clean'] = pd.to_numeric(
                        df['Sent Bit Rate (kbps)'].astype(str).str.replace(',', ''),
                        errors='coerce'
                    ).fillna(0)
                    
                    max_sent_rate = df['Sent_Rate_Clean'].max()
                    metrics.append(MetricCard(title="Tasa Máxima de Envío", value=f"{max_sent_rate:.0f}", unit="kbps"))
        
        return {'metrics': metrics, 'charts': charts, 'detailed_data': None}

    def _process_availability_faults(self, dfs: Dict) -> Dict:
        """Procesa fallos de disponibilidad"""
        metrics = []
        charts = {}
        
        fault_key = next((k for k in dfs.keys() if 'Network Interface Availability Faults' in k), None)
        
        if fault_key:
            df = dfs[fault_key]
            
            if not df.empty and len(df.columns) > 1:
                device_cols = df.columns[1:]
                faults_by_device = {}
                
                for col in device_cols:
                    fault_col = pd.to_numeric(df[col].astype(str).str.replace(',', ''), errors='coerce').fillna(0)
                    fault_count = (fault_col > 0).sum()
                    if fault_count > 0:
                        faults_by_device[str(col)] = int(fault_count)
                
                if faults_by_device:
                    total_faults = sum(faults_by_device.values())
                    metrics.append(MetricCard(title="Total Fallos de Disponibilidad", value=total_faults))
                    
                    charts['faults_by_device'] = [
                        ChartPoint(label=device, value=count)
                        for device, count in sorted(faults_by_device.items(), key=lambda x: x[1], reverse=True)
                    ]
        
        return {'metrics': metrics, 'charts': charts, 'detailed_data': None}

    def _process_interface_status(self, dfs: Dict) -> Dict:
        """Procesa estado de interfaces (DOWN/UP)"""
        metrics = []
        charts = {}
        
        interface_status_key = next((k for k in dfs.keys() if 'FortiGate Interface Down' in k), None)
        
        if interface_status_key:
            df = dfs[interface_status_key]
            
            if not df.empty:
                if 'Status' in df.columns and 'Quantity Observed' in df.columns:
                    df['Qty_Clean'] = pd.to_numeric(
                        df['Quantity Observed'].astype(str).str.replace(',', ''),
                        errors='coerce'
                    ).fillna(0)
                    
                    down_interfaces = df[df['Status'] == 'DOWN']['Qty_Clean'].sum()
                    metrics.append(MetricCard(title="Interfaces en Estado DOWN", value=int(down_interfaces)))
                    
                    down_df = df[df['Status'] == 'DOWN']
                    if not down_df.empty:
                        charts['interfaces_down_by_device'] = [
                            ChartPoint(label=str(row['Device Name']), value=int(row['Qty_Clean']))
                            for _, row in down_df.iterrows()
                        ]
        
        return {'metrics': metrics, 'charts': charts, 'detailed_data': None}