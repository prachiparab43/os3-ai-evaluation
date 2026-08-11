from app.providers.base import LLMProvider
from app.config import ROUTING_POLICY


class RoutingDecision:

    def __init__(self, provider: str, reason: str):
        self.provider = provider
        self.reason = reason


class Router:

    def __init__(
        self,
        local_provider: LLMProvider,
        public_provider: LLMProvider,
    ):
        self.local_provider = local_provider
        self.public_provider = public_provider

        # Store measured latency for each provider.
        self.latencies = {
            "local": [],
            "public": [],
        }

    def record_latency(
        self,
        provider: str,
        latency_ms: float,
    ):
        """
        Record the latency of a successful provider request.
        """

        if provider not in self.latencies:
            return

        self.latencies[provider].append(latency_ms)

        # Keep only the latest 10 measurements.
        self.latencies[provider] = (
            self.latencies[provider][-10:]
        )

    def get_average_latency(
        self,
        provider: str,
    ) -> float | None:
        """
        Return average measured latency.
        """

        values = self.latencies.get(provider, [])

        if not values:
            return None

        return sum(values) / len(values)

    def get_latency_stats(self):
        """
        Return latency statistics for both providers.
        """

        return {
            "local": {
                "samples": len(self.latencies["local"]),
                "average_ms": self.get_average_latency("local"),
            },
            "public": {
                "samples": len(self.latencies["public"]),
                "average_ms": self.get_average_latency("public"),
            },
        }

    def choose_provider(
        self,
        prompt: str,
        policy: str | None = None,
        privacy: str = "standard",
    ) -> RoutingDecision:

        selected_policy = policy or ROUTING_POLICY

        # --------------------------------------------------
        # PRIVACY
        # --------------------------------------------------

        # Sensitive requests must never be sent to the
        # public provider.
        if privacy == "sensitive":
            return RoutingDecision(
                provider="local",
                reason=(
                    "Sensitive request - "
                    "routed to local provider."
                ),
            )

        if selected_policy == "privacy":
            return RoutingDecision(
                provider="local",
                reason=(
                    "Privacy policy - "
                    "routed to local provider."
                ),
            )

        # --------------------------------------------------
        # COST
        # --------------------------------------------------

        if selected_policy == "cost":

            # Local Ollama is preferred because it does not
            # have a per-request API cost.
            #
            # For unusually long prompts, the public provider
            # is selected because hosted models may handle
            # larger/complex requests more efficiently.
            complexity_threshold = 1000

            if len(prompt) > complexity_threshold:
                return RoutingDecision(
                    provider="public",
                    reason=(
                        "Cost policy - prompt exceeds "
                        f"{complexity_threshold} characters; "
                        "public provider selected for complex request."
                    ),
                )

            return RoutingDecision(
                provider="local",
                reason=(
                    "Cost policy - prompt is within the "
                    "local processing threshold; "
                    "local provider preferred."
                ),
            )

        # --------------------------------------------------
        # LATENCY
        # --------------------------------------------------

        if selected_policy == "latency":

            local_latency = self.get_average_latency(
                "local"
            )

            public_latency = self.get_average_latency(
                "public"
            )

            # No latency information yet.
            if (
                local_latency is None
                and public_latency is None
            ):
                return RoutingDecision(
                    provider="local",
                    reason=(
                        "Latency policy - "
                        "no historical latency data; "
                        "local provider selected."
                    ),
                )

            # Only local has measurements.
            if public_latency is None:
                return RoutingDecision(
                    provider="local",
                    reason=(
                        "Latency policy - "
                        f"local average latency is "
                        f"{local_latency:.2f} ms; "
                        "no public latency data available."
                    ),
                )

            # Only public has measurements.
            if local_latency is None:
                return RoutingDecision(
                    provider="public",
                    reason=(
                        "Latency policy - "
                        f"public average latency is "
                        f"{public_latency:.2f} ms; "
                        "no local latency data available."
                    ),
                )

            # Both providers have measurements.
            if local_latency <= public_latency:
                return RoutingDecision(
                    provider="local",
                    reason=(
                        "Latency policy - "
                        f"local is faster "
                        f"({local_latency:.2f} ms vs "
                        f"{public_latency:.2f} ms)."
                    ),
                )

            return RoutingDecision(
                provider="public",
                reason=(
                    "Latency policy - "
                    f"public is faster "
                    f"({public_latency:.2f} ms vs "
                    f"{local_latency:.2f} ms)."
                ),
            )

        # --------------------------------------------------
        # AVAILABILITY
        # --------------------------------------------------

        if selected_policy == "availability":
            return RoutingDecision(
                provider="local",
                reason=(
                    "Availability policy - "
                    "local provider selected first."
                ),
            )

        # --------------------------------------------------
        # INVALID POLICY
        # --------------------------------------------------

        raise ValueError(
            f"Invalid routing policy: {selected_policy}"
        )
