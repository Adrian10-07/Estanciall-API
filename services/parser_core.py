from abc import ABC, abstractmethod
import pandas as pd
import io
import re
from app.models import AnalysisResponse

class BaseProcessor(ABC):
    """Clase abstracta que define el contrato para todos los procesadores."""
    
    @abstractmethod
    def identify(self, content_sample: str) -> bool:
        """Devuelve True si este procesador puede manejar este archivo."""
        pass

    @abstractmethod
    def process(self, file_content: bytes) -> AnalysisResponse:
        """Transforma los bytes del archivo en una respuesta estructurada."""
        pass

def parse_forti_csv(file_content: bytes) -> Dict[str, pd.DataFrame]:
    """
    Parsea un CSV de FortiAnalyzer que contiene múltiples secciones.
    Devuelve un diccionario { 'Nombre Seccion': DataFrame }.
    """
    content_str = file_content.decode('utf-8', errors='ignore')
    sections = {}
    current_section = "default"
    buffer = []

    lines = content_str.split('\n')
    
    for line in lines:
        line = line.strip()
        # Detectar encabezados de sección tipo "###Section Name###"
        if line.startswith('"###') and line.endswith('###"'):
            # Si teníamos datos previos, guardarlos
            if buffer:
                try:
                    df = pd.read_csv(io.StringIO('\n'.join(buffer)))
                    sections[current_section] = df
                except Exception:
                    pass # Ignorar secciones vacías o malformadas
            
            # Limpiar nombre de sección
            current_section = line.replace('"', '').replace('###', '').strip()
            buffer = []
        else:
            if line: # Ignorar líneas vacías
                buffer.append(line)

    # Procesar el último buffer
    if buffer:
        try:
            df = pd.read_csv(io.StringIO('\n'.join(buffer)))
            sections[current_section] = df
        except Exception:
            pass
            
    return sections