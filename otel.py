import atexit
import signal
import time
import os

from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.context import get_current, detach
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter

# ------------------------------------------------------------
# OTEL SETUP
# ------------------------------------------------------------

exporter = OTLPSpanExporter()
processor = BatchSpanProcessor(exporter)

provider = TracerProvider()
provider.add_span_processor(processor)
trace.set_tracer_provider(provider)

from opentelemetry.util._decorator import _agnosticcontextmanager



def shutdown_otel(signum=None):
    print(f"Shutting down OpenTelemetry (signal: {signum})")
    provider = trace.get_tracer_provider()
    # Gracefully end the current span hierarchy if it is still running
    curr = trace.get_current_span()
    while curr and curr.is_recording():
        if curr and curr.is_recording():
            print(f"Ending span {curr.get_span_context().span_id}")
            curr.set_attribute("bsb.active_on_shutdown", "true")
            curr.end()

        token = getattr(curr, "_ctx_token", None)
        if token:
            detach(token)
        curr = trace.get_current_span()

    # Gracefully shutdown the trace provider
    try:
        provider.shutdown()
    except Exception:
        pass

    # Reraise the previous signal handler
    if signum is not None:
        signal.signal(signum, prev_handlers[signum])
        signal.raise_signal(signum)

class TerminationError(Exception):
    pass

def handler(sig, frame):
    raise TerminationError()

signal.signal(signal.SIGTERM, handler)
tracer = trace.get_tracer(__name__)

with tracer.start_as_current_span("normal_run_example") as span:
    span.set_attribute("example.attribute", "normal_execution")
    # os.kill(os.getpid(), signal.SIGTERM)
    time.sleep(10)
#
# # Run shutdown on interceptable termination signals
# prev_handlers = {}
# for s in ("SIGINT", "SIGTERM", "SIGHUP"):
#     sig = getattr(signal, s, None)
#     if sig is None:
#         continue
#     prev_handlers[sig] = signal.signal(sig, lambda signum, frame, _s=sig: shutdown_otel(_s))
#
#
# # ------------------------------------------------------------
# # NORMAL EXAMPLE
# # ------------------------------------------------------------
#
# from mpi4py.MPI import COMM_WORLD
#
# def main_normal():
#     print(tracer.__class__)
#     with tracer.start_as_current_span("normal_run_example") as span:
#         span.set_attribute("example.attribute", "normal_execution")
#         time.sleep(0.2)
#         with tracer.start_as_current_span("nested_run_example") as span2:
#             time.sleep(0.5)
#             # COMM_WORLD.Abort()
#             time.sleep(10)
#
#
# if __name__ == "__main__":
#     main_normal()
