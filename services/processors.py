from app.services.parser_core import BaseProcessor
from app.models import AnalysisResponse
from app.services.controllers.vpn_controller import VPNController
from app.services.controllers.threat_controller import ThreatController
from app.services.controllers.bandwidth_controller import BandwidthController
from app.services.controllers.protection360_controller import Protection360Controller
from app.services.controllers.security_review_controller import SecurityReviewController


# ============================================
# PROCESADORES (ADAPTADORES)
# ============================================
# Cada clase Processor implementa BaseProcessor e inyecta un controlador

class VPNProcessor(BaseProcessor):
    """Procesador de reportes VPN que delega la lógica al VPNController"""
    
    def __init__(self):
        self.controller = VPNController()

    def identify(self, content_sample: str) -> bool:
        return "VPN_Mensual" in content_sample or "ssl-tunnel" in content_sample

    def process(self, file_content: bytes) -> AnalysisResponse:
        return self.controller.process(file_content)


class ThreatProcessor(BaseProcessor):
    """Procesador de reportes de amenazas que delega la lógica al ThreatController"""
    
    def __init__(self):
        self.controller = ThreatController()

    def identify(self, content_sample: str) -> bool:
        return "Amenazas_cocodi" in content_sample or "Threat Level" in content_sample

    def process(self, file_content: bytes) -> AnalysisResponse:
        return self.controller.process(file_content)


class BandwidthProcessor(BaseProcessor):
    """Procesador de reportes de ancho de banda que delega la lógica al BandwidthController"""
    
    def __init__(self):
        self.controller = BandwidthController()

    def identify(self, content_sample: str) -> bool:
        return "Bandwidth and Applications" in content_sample or "Sent" in content_sample

    def process(self, file_content: bytes) -> AnalysisResponse:
        return self.controller.process(file_content)


class Protection360Processor(BaseProcessor):
    """Procesador de reportes 360 Protection que delega la lógica al Protection360Controller"""
    
    def __init__(self):
        self.controller = Protection360Controller()

    def identify(self, content_sample: str) -> bool:
        return "FortiCare 360" in content_sample or "Monitoring Inventory" in content_sample

    def process(self, file_content: bytes) -> AnalysisResponse:
        return self.controller.process(file_content)


class SecurityReviewProcessor(BaseProcessor):
    """Procesador de reportes de Security Review que delega la lógica al SecurityReviewController"""
    
    def __init__(self):
        self.controller = SecurityReviewController()

    def identify(self, content_sample: str) -> bool:
        return "Security Review" in content_sample or "Degree Threats" in content_sample

    def process(self, file_content: bytes) -> AnalysisResponse:
        return self.controller.process(file_content)