from fastapi import APIRouter

from app.apis import (
    auth,
    chat,
    user,
    conversation,
    tool,
    skill,
    agent,
    context_builder,
    context_provider,
    file,
    vector_db,
)


routers = APIRouter()

routers.include_router(auth.router)
routers.include_router(chat.router)
routers.include_router(user.router)
routers.include_router(conversation.router)
routers.include_router(tool.router)
routers.include_router(skill.router)
routers.include_router(agent.router)
routers.include_router(context_builder.router)
routers.include_router(context_provider.router)
routers.include_router(file.router)
routers.include_router(vector_db.router)