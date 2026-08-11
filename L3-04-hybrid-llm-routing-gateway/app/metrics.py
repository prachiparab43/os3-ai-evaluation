class Metrics:

    def __init__(self):
        self.total_requests = 0
        self.local_requests = 0
        self.public_requests = 0
        self.fallbacks = 0
        self.total_latency_ms = 0.0

    def record_request(
        self,
        provider: str,
        latency_ms: float,
        fallback_used: bool = False,
    ):
        self.total_requests += 1

        if provider == "local":
            self.local_requests += 1

        elif provider == "public":
            self.public_requests += 1

        if fallback_used:
            self.fallbacks += 1

        self.total_latency_ms += latency_ms

    def get_metrics(self):

        if self.total_requests == 0:
            average_latency = 0.0
        else:
            average_latency = (
                self.total_latency_ms
                / self.total_requests
            )

        return {
            "total_requests": self.total_requests,
            "local_requests": self.local_requests,
            "public_requests": self.public_requests,
            "fallbacks": self.fallbacks,
            "average_latency_ms": round(
                average_latency,
                2
            ),
        }