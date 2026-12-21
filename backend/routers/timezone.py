from fastapi import APIRouter, HTTPException, Query
from backend.services.datetime_tools import DateTimeError, convert_timezone

router = APIRouter(prefix="/api/timezone", tags=["Time zones"])

@router.get("/convert")
def timezone_conversion(
    local_datetime: str = Query(..., min_length=16, max_length=32),
    from_timezone: str = Query(..., min_length=3, max_length=64),
    to_timezone: str = Query(..., min_length=3, max_length=64),
):
    try:
        return convert_timezone(local_datetime, from_timezone, to_timezone)
    except DateTimeError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
