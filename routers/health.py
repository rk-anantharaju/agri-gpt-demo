from fastapi import APIRouter

router = APIRouter()


@router.get("/hi", summary="Say Hi", tags=["Health"])
async def hi():
    """Returns a greeting."""
    return {"message": "Hi Claude !!"}
