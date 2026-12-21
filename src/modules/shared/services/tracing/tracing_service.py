from typing import Optional

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.requests import RequestsInstrumentor
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

from modules.shared.services.logger.logger_service import LoggerService
from modules.shared.settings.settings import Settings

TRACES_EXPORT_PATH = "v1/traces"


class TracingService:
    _initialized: bool = False

    def __init__(self, settings: Settings) -> None:
        self.__settings = settings
        self.__logger = LoggerService("TracingService")

    def setup(self) -> None:
        if TracingService._initialized:
            return

        endpoint = self.__resolve_endpoint()
        if not endpoint:
            self.__logger.info(
                "Tracing desabilitado: OTEL_EXPORTER_OTLP_ENDPOINT ausente."
            )
            return

        service_name = self.__settings.OTEL_SERVICE_NAME
        resource = Resource.create(
            {
                "service.name": service_name,
                "deployment.environment": self.__settings.APP_ENV,
            }
        )
        provider = TracerProvider(resource=resource)
        provider.add_span_processor(
            BatchSpanProcessor(OTLPSpanExporter(endpoint=endpoint))
        )
        trace.set_tracer_provider(provider)
        RequestsInstrumentor().instrument()
        TracingService._initialized = True
        self.__logger.info(
            f"Tracing OpenTelemetry inicializado para <yellow>{service_name}</yellow>."
        )

    def __resolve_endpoint(self) -> Optional[str]:
        endpoint = self.__settings.OTEL_EXPORTER_OTLP_ENDPOINT
        if not endpoint or not endpoint.strip():
            return None

        normalized = endpoint.strip().rstrip("/")
        if normalized.endswith(f"/{TRACES_EXPORT_PATH}"):
            return normalized
        return f"{normalized}/{TRACES_EXPORT_PATH}"
