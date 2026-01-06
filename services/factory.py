from app.services.parser_core import BaseProcessor
from app.services.processors import (
    VPNProcessor, 
    ThreatProcessor, 
    BandwidthProcessor, 
    Protection360Processor, 
    SecurityReviewProcessor
)
from app.models import AnalysisResponse

class ReportProcessorFactory:
    def __init__(self):
        # Registrar los procesadores disponibles
        self.processors: list[BaseProcessor] = [
            VPNProcessor(),
            ThreatProcessor(),
            BandwidthProcessor(),
            Protection360Processor(),
            SecurityReviewProcessor()
        ]

    def process_file(self, file_content: bytes) -> AnalysisResponse:
        # Decodificar una muestra pequeña para identificación (primeros 2KB)
        try:
            sample_text = file_content[:2048].decode('utf-8', errors='ignore')
        except:
            sample_text = ""

        # Iterar sobre procesadores para encontrar el adecuado
        for processor in self.processors:
            if processor.identify(sample_text):
                return processor.process(file_content)

        # Fallback si no se detecta
        return AnalysisResponse(
            file_type_detected="Unknown / Unsupported",
            processed_successfully=False,
            summary_metrics=[],
            charts={}
        )

# Instancia global
processor_factory = ReportProcessorFactory()