from fastapi import FastAPI

from routers.chat import router as chat_router
from routers.health import router as health_router
from routers.webhook import router as webhook_router
from services.agent_service import build_agent

print("\nBUILDING AGENT AT STARTUP...")
app_agent = build_agent()
print("AGENT BUILD COMPLETE\n")

app = FastAPI(title="AgriGPT Agent")
app.state.app_agent = app_agent

app.include_router(webhook_router)
app.include_router(health_router)
app.include_router(chat_router)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8030)
