"""Development entry point — single-worker Uvicorn with hot reload.

Production uses Gunicorn + UvicornWorker (see infra/gunicorn.conf.py):
    gunicorn -c infra/gunicorn.conf.py app.main:app
"""

import os

import uvicorn

if __name__ == '__main__':
    uvicorn.run(
        'app.main:app',
        host=os.getenv('UVICORN_HOST', '0.0.0.0'),
        port=int(os.getenv('UVICORN_PORT', '5000')),
        reload=True,
        log_level=os.getenv('UVICORN_LOG_LEVEL', 'debug'),
        loop='auto',
        http='auto',
    )
