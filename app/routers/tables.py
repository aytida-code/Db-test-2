# Multiplication-table API routes that generate and store user queries.
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import asc, desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import get_current_user
from app.database import get_db
from app.models import MultiplicationQuery, UserAccount
from app.schemas import (
    MultiplicationQueryCreate,
    MultiplicationQueryRead,
    MultiplicationQueryUpdate,
    MultiplyNumbersRequest,
    MultiplyNumbersResponse,
)

router = APIRouter(prefix="/tables", tags=["tables"])

ALLOWED_SORT_FIELDS = {"id", "number", "created_at", "updated_at"}


def build_table(number: int) -> list[dict[str, int]]:
    return [{"multiplier": multiplier, "result": number * multiplier} for multiplier in range(1, 11)]


async def get_owned_query(query_id: int, db: AsyncSession, current_user: UserAccount) -> MultiplicationQuery:
    result = await db.execute(
        select(MultiplicationQuery).where(
            MultiplicationQuery.id == query_id,
            MultiplicationQuery.owner_id == current_user.id,
        )
    )
    query = result.scalar_one_or_none()
    if query is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Stored query not found")
    return query


@router.post("", response_model=MultiplicationQueryRead, status_code=status.HTTP_201_CREATED)
async def create_table_query(
    payload: MultiplicationQueryCreate,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
) -> MultiplicationQuery:
    stored = MultiplicationQuery(
        number=payload.number,
        table_values=build_table(payload.number),
        owner_id=current_user.id,
    )
    db.add(stored)
    await db.commit()
    await db.refresh(stored)
    return stored


@router.get("", response_model=list[MultiplicationQueryRead])
async def list_table_queries(
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    sort_by: str = Query(default="created_at"),
    sort_order: str = Query(default="desc", pattern="^(asc|desc)$"),
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
) -> list[MultiplicationQuery]:
    if sort_by not in ALLOWED_SORT_FIELDS:
        supported = ", ".join(sorted(ALLOWED_SORT_FIELDS))
        raise HTTPException(status_code=400, detail=f"Invalid sort_by value. Supported: {supported}")
    order_column = getattr(MultiplicationQuery, sort_by)
    order_clause = asc(order_column) if sort_order == "asc" else desc(order_column)
    result = await db.execute(
        select(MultiplicationQuery)
        .where(MultiplicationQuery.owner_id == current_user.id)
        .order_by(order_clause)
        .offset(offset)
        .limit(limit)
    )
    return list(result.scalars().all())


@router.post("/multiply", response_model=MultiplyNumbersResponse)
async def multiply_numbers(payload: MultiplyNumbersRequest) -> MultiplyNumbersResponse:
    return MultiplyNumbersResponse(left=payload.left, right=payload.right, result=payload.left * payload.right)


@router.get("/{query_id}", response_model=MultiplicationQueryRead)
async def get_table_query(
    query_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
) -> MultiplicationQuery:
    return await get_owned_query(query_id, db, current_user)


@router.patch("/{query_id}", response_model=MultiplicationQueryRead)
async def update_table_query(
    query_id: int,
    payload: MultiplicationQueryUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
) -> MultiplicationQuery:
    stored = await get_owned_query(query_id, db, current_user)
    if payload.number is None:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="At least one field must be provided")
    stored.number = payload.number
    stored.table_values = build_table(payload.number)
    await db.commit()
    await db.refresh(stored)
    return stored


@router.delete("/{query_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_table_query(
    query_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
) -> None:
    stored = await get_owned_query(query_id, db, current_user)
    await db.delete(stored)
    await db.commit()
    return None
