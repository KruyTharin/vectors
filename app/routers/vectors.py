from fastapi import APIRouter

router = APIRouter(
    prefix="/vectors",
    tags=["vectors"],
    responses={404: {"description": "Not found"}},
)

@router.get("/")
async def get_vectors():
    return {"message": "Hello Bigger Applications!"}