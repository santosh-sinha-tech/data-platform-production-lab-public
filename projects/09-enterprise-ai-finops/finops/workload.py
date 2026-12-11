"""Seeded, paired synthetic business requests and model profiles."""
from dataclasses import dataclass
from datetime import date, timedelta
from random import Random
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

Scenario = Literal['normal', 'duplicate', 'token-growth', 'retry-storm', 'fallback',
                   'tool-surge', 'tenant-spike', 'price-change', 'model-failure',
                   'evaluation-failure', 'partial-workflow']

Money = Annotated[int, Field(ge=0, le=100_000)]  # Nanodollars per token


class Rates(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    input: Money
    output: Money
    cached: Money


class Pricing(BaseModel):
    model_config = ConfigDict(extra='forbid')
    economy: Rates
    balanced: Rates
    premium: Rates


def catalog():
    return Pricing(economy=Rates(input=200, output=600, cached=60),
                   balanced=Rates(input=750, output=2100, cached=220),
                   premium=Rates(input=2500, output=6500, cached=700))


class Settings(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    requests: int = Field(120, ge=1, le=100_000)
    seed: int = Field(42, ge=0, le=2**32 - 1)
    complex_pct: int = Field(40, ge=0, le=100)
    quality: int = Field(76, ge=0, le=100)
    latency_ms: int = Field(2200, ge=100, le=10000)
    tenant_budget_cents: int = Field(100, ge=0, le=100_000_000)
    app_budget_cents: int = Field(60, ge=0, le=100_000_000)
    daily_budget_pct: int = Field(50, ge=1, le=100)
    warning_pct: int = Field(80, ge=1, le=100)
    days: int = Field(1, ge=1, le=60)
    shared_policy: Literal['equal', 'direct-weighted'] = 'equal'
    shared_cents: int = Field(1, ge=0, le=100_000_000)
    scenario: Scenario = 'normal'
    pricing: Pricing = Field(default_factory=catalog)
    anomaly_multiplier: float = Field(1.8, ge=1.05, le=10)


@dataclass(frozen=True)
class Profile:
    simple_quality: int
    complex_quality: int
    latency: int
    failure_pct: int


PROFILES = {
    'economy': Profile(83, 59, 320, 6),
    'balanced': Profile(90, 78, 610, 4),
    'premium': Profile(95, 91, 960, 2),
}
STRATEGIES = ('premium', 'cheapest', 'quality-aware')
CENT = 10_000_000
WORKFLOWS = ('summarize', 'knowledge-search', 'case-resolution')
APPS = ('workspace', 'knowledge', 'operations')
TENANTS = ('atlas', 'cedar', 'nova')
# Budgets are scoped by synthetic UTC calendar day and month.
TIMESTAMP = '2026-11-01T12:00:00+00:00'


@dataclass(frozen=True)
class Request:
    id: int
    tenant: str
    app: str
    workflow: str
    complex: bool
    input: int
    output: int
    cached: int
    tools: int
    retrieval: int
    tool_unit: int
    timestamp: str = TIMESTAMP

    @property
    def affected(self):
        return self.id % 3 == 0


def generate(settings):
    # Reproducible workload uses a seeded random sequence.
    rng = Random(settings.seed)  # nosec B311
    dates = [(date(2026, 11, 1) + timedelta(days=day)).isoformat() + TIMESTAMP[10:]
             for day in range(settings.days)]
    for index in range(settings.requests):
        tenant = rng.choice(TENANTS)
        kind = rng.randrange(3)
        complex_task = rng.randrange(100) < settings.complex_pct
        input_tokens = rng.randint(240, 720) * (4 if complex_task else 1)
        output = rng.randint(65, 160) * (3 if complex_task else 1)
        cached = input_tokens // 4 if index % 4 == 0 else 0
        tools = rng.randint(1, 3) if kind == 2 else 0
        tool_unit = 65_000
        if index % 3 == 0:
            if settings.scenario == 'token-growth':
                input_tokens *= 5
            if settings.scenario == 'tenant-spike':
                tenant = 'atlas'
                input_tokens *= 3
            if settings.scenario == 'tool-surge':
                tools += 10
                tool_unit *= 4
        yield Request(index, tenant, APPS[kind], WORKFLOWS[kind], complex_task,
                      input_tokens, output, cached, tools, 115_000 if kind == 1 else 0,
                      tool_unit, dates[index * settings.days // settings.requests])
