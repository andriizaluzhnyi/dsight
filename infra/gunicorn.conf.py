"""Gunicorn production configuration for FastAPI (ASGI).

Usage:
    gunicorn -c infra/gunicorn.conf.py app.main:app

Environment overrides (all optional):
    GUNICORN_WORKERS          worker processes      default: cpu_count + 1
    GUNICORN_TIMEOUT          worker timeout (s)    default: 120
    GUNICORN_KEEPALIVE        keep-alive (s)        default: 5
    GUNICORN_GRACEFUL_TIMEOUT graceful shutdown (s) default: 30
    GUNICORN_MAX_REQUESTS     requests before recycle default: 10000
    GUNICORN_MAX_REQUESTS_JITTER jitter on recycle  default: 1000
    GUNICORN_LOG_LEVEL        log verbosity         default: info
    GUNICORN_PORT             bind port             default: 5000
"""

import os
from typing import Any

# --- Socket ---
_port = os.getenv('GUNICORN_PORT', os.getenv('UVICORN_PORT', '5000'))
bind = f'0.0.0.0:{_port}'
backlog = 2048

# --- Workers ---
# UvicornWorker runs its own asyncio event loop per process.
# Formula: cpu_count + 1 (not 2*N+1 — that's for blocking WSGI workers).
workers = int(os.getenv('GUNICORN_WORKERS', 2))

# ASGI worker — required for FastAPI. Do NOT use gevent/eventlet here.
worker_class = 'uvicorn.workers.UvicornWorker'

# --- Requests ---
# Recycle workers periodically to guard against memory leaks.
max_requests = int(os.getenv('GUNICORN_MAX_REQUESTS', 10000))
max_requests_jitter = int(os.getenv('GUNICORN_MAX_REQUESTS_JITTER', 1000))

# --- Timeouts ---
timeout = int(os.getenv('GUNICORN_TIMEOUT', 120))
keepalive = int(os.getenv('GUNICORN_KEEPALIVE', 5))
graceful_timeout = int(os.getenv('GUNICORN_GRACEFUL_TIMEOUT', 30))

# Preload Application
# Disabled: loading the app in the master process before fork corrupts native thread pools
# (e.g. Polars/Rayon, NumPy/BLAS) because forked workers inherit broken pool state.
# Each worker loads the app independently, which is safer and correct.
preload_app = False

# --- Logging ---
loglevel = os.getenv('GUNICORN_LOG_LEVEL', 'info')
accesslog = '-'   # stdout
errorlog = '-'    # stderr
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s" %(D)s'

# --- Process ---
proc_name = 'dsight_api'
daemon = False
pidfile = None
umask = 0
user = None
group = None
tmp_upload_dir = None

# SSL (if needed)
# keyfile = None
# certfile = None


# Hook parameters are typed `Any`: gunicorn (gunicorn.arbiter.Arbiter,
# gunicorn.workers.base.Worker) ships no type stubs and isn't a dev
# dependency, so its classes aren't available for annotation here.


def post_fork(server: Any, worker: Any) -> None:
    '''
    Called just after a worker has been forked.
    With preload_app=False each worker initializes its own DB connections and
    session cache from scratch, so no cleanup is required here.
    '''
    server.log.info(f'Worker spawned (pid: {worker.pid})')


def pre_fork(server: Any, worker: Any) -> None:
    '''
    Called just before a worker is forked.
    '''
    pass


def pre_exec(server: Any) -> None:
    '''
    Called just before a new master process is forked.
    '''
    server.log.info('Forked child, re-executing.')


def when_ready(server: Any) -> None:
    server.log.info(f'Server is ready. Spawning {workers} workers.')


def worker_int(worker: Any) -> None:
    worker.log.info(f'Worker received INT or QUIT (pid: {worker.pid})')


def worker_abort(worker: Any) -> None:
    worker.log.info(f'Worker received SIGABRT (pid: {worker.pid})')
