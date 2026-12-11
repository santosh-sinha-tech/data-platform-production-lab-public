"""Atomic reservation and idempotent accounting using integer nanodollars."""
import sqlite3
from contextlib import closing, contextmanager, nullcontext
from dataclasses import dataclass
from threading import get_ident

from .workload import CENT, TIMESTAMP


@dataclass(frozen=True)
class Attempt:
    request_id: int
    execution_id: int
    model: str
    input: int
    output: int
    cached: int
    tool_count: int
    tool: int
    retrieval: int
    model_cost: int
    status: str
    quality: int | None
    passed: bool
    latency_ms: int
    gateway_ns: int
    retry: bool
    fallback: bool
    timestamp: str = TIMESTAMP

    @property
    def total(self):
        return self.model_cost + self.tool + self.retrieval


class Ledger:
    def __init__(self, path):
        self.path = path
        self.owner = get_ident()
        self.anchor = self.connect()
        self.anchor.executescript("""
            CREATE TABLE IF NOT EXISTS budget (
                scope TEXT, period TEXT, ceiling INTEGER, spent INTEGER DEFAULT 0,
                held INTEGER DEFAULT 0, PRIMARY KEY(scope, period)
            );
            CREATE TABLE IF NOT EXISTS outcome (
                id INTEGER PRIMARY KEY, tenant TEXT, app TEXT, workflow TEXT,
                reserved INTEGER, status TEXT, timestamp TEXT, passed INTEGER DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS attempt (
                request_id INTEGER REFERENCES outcome(id), execution_id INTEGER,
                model TEXT, input INTEGER, output INTEGER, cached INTEGER,
                tool_count INTEGER, tool INTEGER, retrieval INTEGER, model_cost INTEGER,
                status TEXT, quality INTEGER, passed INTEGER, latency_ms INTEGER,
                gateway_ns INTEGER, retry INTEGER, fallback INTEGER, timestamp TEXT,
                PRIMARY KEY(request_id, execution_id)
            );
            CREATE VIEW IF NOT EXISTS attempt_cost AS
                SELECT *, model_cost+tool+retrieval AS cost FROM attempt;
        """)

    def connect(self):
        connection = sqlite3.connect(self.path, uri=True, isolation_level=None, timeout=10)
        connection.row_factory = sqlite3.Row
        connection.execute('PRAGMA foreign_keys=ON')
        return connection

    def close(self):
        self.anchor.close()

    @contextmanager
    def transaction(self):
        connection = nullcontext(self.anchor) if get_ident() == self.owner else closing(self.connect())
        with connection as db:
            db.execute('BEGIN IMMEDIATE')
            try:
                yield db
                db.commit()
            except BaseException:
                db.rollback()
                raise

    @staticmethod
    def scopes(request, settings):
        for scope, cents in ((request.tenant, settings.tenant_budget_cents),
                             (f'{request.tenant}/{request.app}', settings.app_budget_cents)):
            monthly = cents * CENT
            yield scope, request.timestamp[:10], monthly * settings.daily_budget_pct // 100
            yield scope, request.timestamp[:7], monthly

    def remaining(self, request, settings):
        amounts = []
        for scope, period, ceiling in self.scopes(request, settings):
            row = self.anchor.execute(
                'SELECT ceiling-spent-held FROM budget WHERE scope=? AND period=?',
                (scope, period),
            ).fetchone()
            amounts.append(row[0] if row else ceiling)
        return min(amounts)

    def reserve(self, request, settings, amount):
        if amount < 0:
            raise ValueError('invalid reservation')
        scopes = list(self.scopes(request, settings))
        with self.transaction() as db:
            if db.execute('SELECT 1 FROM outcome WHERE id=?', (request.id,)).fetchone():
                return 'duplicate'
            for scope, period, ceiling in scopes:
                db.execute('INSERT OR IGNORE INTO budget(scope, period, ceiling) VALUES (?,?,?)',
                           (scope, period, ceiling))
            rows = [db.execute('SELECT ceiling, spent, held FROM budget WHERE scope=? AND period=?',
                               (scope, period)).fetchone() for scope, period, _ in scopes]
            allowed = all(spent + held + amount <= ceiling for ceiling, spent, held in rows)
            status = 'reserved' if allowed else 'budget rejected'
            db.execute('INSERT INTO outcome(id, tenant, app, workflow, reserved, status, timestamp) VALUES (?,?,?,?,?,?,?)',
                       (request.id, request.tenant, request.app, request.workflow,
                        amount if allowed else 0, status, request.timestamp))
            if allowed:
                db.executemany('UPDATE budget SET held=held+? WHERE scope=? AND period=?',
                               ((amount, scope, period) for scope, period, _ in scopes))
            return status

    def reject(self, request, settings, status):
        with self.transaction() as db:
            db.executemany('INSERT OR IGNORE INTO budget(scope,period,ceiling) VALUES (?,?,?)',
                           self.scopes(request, settings))
            db.execute('INSERT OR IGNORE INTO outcome(id, tenant, app, workflow, reserved, status, timestamp) VALUES (?,?,?,?,0,?,?)',
                       (request.id, request.tenant, request.app, request.workflow, status, request.timestamp))

    def settle(self, request, settings, attempts, status, passed):
        unique = {event.execution_id: event for event in attempts}
        if any(event.request_id != request.id or event.timestamp != request.timestamp or min(event.model_cost, event.tool, event.retrieval) < 0
               or unique[event.execution_id] != event for event in attempts):
            raise ValueError('invalid usage event')
        actual = sum(event.total for event in unique.values())
        with self.transaction() as db:
            row = db.execute('SELECT * FROM outcome WHERE id=?', (request.id,)).fetchone()
            if row is None or (row['tenant'], row['app'], row['workflow'], row['timestamp']) != (
                request.tenant, request.app, request.workflow, request.timestamp
            ):
                raise ValueError('invalid attribution')
            if row['status'] != 'reserved':
                return 'duplicate'
            if actual > row['reserved']:
                raise ValueError('actual exceeds reservation')
            db.executemany(
                'INSERT INTO attempt VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                (tuple(vars(event).values()) for event in unique.values()),
            )
            db.executemany('UPDATE budget SET held=held-?, spent=spent+? WHERE scope=? AND period=?',
                           ((row['reserved'], actual, scope, period)
                            for scope, period, _ in self.scopes(request, settings)))
            db.execute('UPDATE outcome SET status=?, passed=? WHERE id=?', (status, passed, request.id))
            return 'settled'
