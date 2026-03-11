"""Skill API: Manages agent skills."""

from fastapi import APIRouter, Depends, HTTPException, Query, Body

from app.apis.schemas.skill_schema import (
    SkillResponse,
)
from app.core.deps import SessionDep, CurrentUser
from app.core.logger import logger
from app.ai.skills import skill_registry


router = APIRouter(tags=["skill"], prefix="/skill")


# ============================================================================
# Skill Management Endpoints (Read Only)
# ============================================================================


@router.get("/list", response_model=list[SkillResponse])
async def list_skills(
    current_user: CurrentUser,
):
    """
    List all available skills from registry.

    Returns skill definitions with name, description, and content.
    """
    skills = []
    for skill_name in skill_registry.skill_names:
        skill = skill_registry.get(skill_name)
        if skill:
            skills.append(SkillResponse(
                name=skill.name,
                description=skill.description,
                content=skill.content,
                metadata=skill.metadata,
            ))
    return skills



@router.get("/{skill_name}", response_model=SkillResponse)
async def get_skill(
    skill_name: str,
    current_user: CurrentUser,
):
    """
    Get a specific skill definition by name.

    Returns skill definition with name, description, content, and metadata.
    """
    skill = skill_registry.get(skill_name)
    if not skill:
        raise HTTPException(
            status_code=404,
            detail=f"Skill '{skill_name}' not found"
        )

    return SkillResponse(
        name=skill.name,
        description=skill.description,
        content=skill.content,
        metadata=skill.metadata,
    )
