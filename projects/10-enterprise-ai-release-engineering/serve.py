import os
import uvicorn

uvicorn.run('app:app', host='0.0.0.0', port=int(os.getenv('PORT','8000')),  # nosec B104 - container listener
            access_log=False, proxy_headers=False, server_header=False,
            limit_concurrency=32, timeout_keep_alive=5)
