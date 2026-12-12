from flask import Flask
import signal
import sys
from prometheus_client import make_wsgi_app, Counter, Histogram
from werkzeug.middleware.dispatcher import DispatcherMiddleware
import time

app = Flask(__name__)

# --- PROMETHEUS METRICS DEFINITIONS ---
# 1. Counter: Total number of requests
REQUEST_COUNT = Counter('http_requests_total', 'Total HTTP Requests', ['method', 'endpoint', 'http_status'])

# 2. Histogram: Latency of requests (in seconds)
REQUEST_LATENCY = Histogram('http_request_duration_seconds', 'HTTP Request Latency', ['method', 'endpoint'])

# 3. Gauge: Average response time (we will use a simple counter for sum and count)
# Actually, Prometheus handles averages natively using sum/count in Grafana, but we can track it explicitly if we want.

@app.route("/api/v1/hello")
def hello():
    start_time = time.time()
    
    # Respond with hello
    response_text = "hello v3\n"
    
    # Record metrics
    REQUEST_COUNT.labels(method='GET', endpoint='/api/v1/hello', http_status=200).inc()
    REQUEST_LATENCY.labels(method='GET', endpoint='/api/v1/hello').observe(time.time() - start_time)
    
    return response_text

# A dummy endpoint just to have another 200 OK
@app.route("/api/v1/status")
def status():
    return "OK\n"

# Add prometheus WSGI middleware to serve /metrics automatically
app.wsgi_app = DispatcherMiddleware(app.wsgi_app, {
    '/metrics': make_wsgi_app()
})

def handle_sigterm(signum, frame):
    print("SIGTERM received, shutting down gracefully...", flush=True)
    sys.exit(0)

signal.signal(signal.SIGTERM, handle_sigterm)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)