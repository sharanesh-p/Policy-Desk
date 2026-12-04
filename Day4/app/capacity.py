"""Back-of-the-envelope capacity, latency (Little's law), and unit pricing estimates."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Load:
    """All traffic, token, latency, cache, and model-price assumptions."""

    users: int = 10000
    daily_active_share: float = 0.2
    questions_per_active_user: float = 5
    peak_hour_share: float = 0.15
    burst_factor: float = 5
    input_tokens: int = 3000
    output_tokens: int = 500
    model_seconds: float = 2.0
    cache_hit_share: float = 0.0
    price_input_per_million: float = 0.3
    price_output_per_million: float = 2.5


def estimate(load: Load) -> dict[str, float]:
    """Estimate daily volume, burst concurrency, token totals, and model cost."""
    # Total daily questions = total users * fraction active today * questions per active user.
    questions = load.users * load.daily_active_share * load.questions_per_active_user
    # Peak-hour arrival rate = (daily questions * peak-hour share) / 3600 seconds in an hour.
    peak = questions * load.peak_hour_share / 3600
    # Short-window burst rate scales peak-hour rate by burst_factor.
    burst = peak * load.burst_factor
    # Only cache misses hit the model; cache hits cost zero model tokens.
    calls = questions * (1 - load.cache_hit_share)
    # Daily token totals = uncached model calls * tokens per call.
    input_tokens = calls * load.input_tokens
    output_tokens = calls * load.output_tokens
    # Daily model bill = sum of (tokens / 1,000,000) * price per million tokens.
    cost_day = (
        input_tokens * load.price_input_per_million
        + output_tokens * load.price_output_per_million
    ) / 1_000_000
    return {
        "questions_per_day": questions,
        # Average arrival rate = daily questions / 86,400 seconds in a day.
        "average_per_second": questions / 86_400,
        "peak_per_second": peak,
        "burst_per_second": burst,
        # Little's law: in-flight calls = uncached burst arrival rate * model response time.
        "model_calls_in_flight": burst * (1 - load.cache_hit_share) * load.model_seconds,
        "input_tokens_per_day": input_tokens,
        "output_tokens_per_day": output_tokens,
        "model_cost_per_day": cost_day,
        # Monthly model bill assumes a 30-day month.
        "model_cost_per_month": cost_day * 30,
    }


def price_per_user(
    model_month: float, fixed_month: float, users: int, gross_margin: float
) -> dict[str, float]:
    """Compute monthly cost per user and target price for a given gross margin."""
    if users <= 0:
        raise ValueError("users must be positive")
    if not 0 <= gross_margin < 1:
        raise ValueError("gross_margin must be in [0, 1)")
    # Unit cost spreads total monthly cost (variable model + fixed infra) across all users.
    cost = (model_month + fixed_month) / users
    # Price for target gross margin = cost / (1 - gross_margin).
    price = cost / (1 - gross_margin)
    return {"cost_per_user": cost, "price_per_user": price}
