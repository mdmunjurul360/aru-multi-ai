"""Convenience runner:  python run.py

Local: binds 127.0.0.1:8000 with reload.
Deployed (Railway/Render set $PORT): binds 0.0.0.0:$PORT, no reload.
"""
import os

import uvicorn

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    deployed = "PORT" in os.environ
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0" if deployed else "127.0.0.1",
        port=port,
        reload=not deployed,
    )
