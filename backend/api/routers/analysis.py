from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Annotated, Any, Literal

from fastapi import (
    APIRouter,
    File,
    HTTPException,
    Query,
    UploadFile,
)

from backend.analysis_service import analyze_file

from backend.api.schemas import (
    AnalysisResponse,
    ErrorResponse,
)

from backend.data_loader import (
    MAX_FILE_SIZE_BYTES,
    SUPPORTED_EXTENSIONS,
)


router = APIRouter(
    prefix="/analysis",
    tags=["Analysis"],
)

CHUNK_SIZE = 1024 * 1024


@router.post(
    "/upload",
    response_model=AnalysisResponse,
    response_model_by_alias=True,
    responses={
        400: {
            "model": ErrorResponse,
            "description": "Invalid filename or empty file.",
        },
        413: {
            "model": ErrorResponse,
            "description": "File size exceeds limit.",
        },
        415: {
            "model": ErrorResponse,
            "description": "Unsupported file format.",
        },
        422: {
            "model": ErrorResponse,
            "description": "Invalid request or dataset.",
        },
    },
)


def upload_analysis(
    file: Annotated[
        UploadFile,
        File(description="CSV or XLSX dataset"),
    ],
    engine: Annotated[
        Literal["pandas", "duckdb"],
        Query(description="Analytics engine"),
    ] = "pandas",
) -> dict[str, Any]:
    """Yuklenen veri dosyasini analiz eder."""

    filename = file.filename or ""

    if (
        not filename.strip()
        or "/" in filename
        or "\\" in filename
        or ":" in filename
        or any(ord(char) < 32 for char in filename)
    ):
        raise HTTPException(
            status_code=400,
            detail="Invalid filename.",
        )

    extension = Path(filename).suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=415,
            detail="Unsupported file format.",
        )

    if (
        file.size is not None
        and file.size > MAX_FILE_SIZE_BYTES
    ):
        raise HTTPException(
            status_code=413,
            detail="File size exceeds limit.",
        )

    with TemporaryDirectory(
        prefix="insightai_"
    ) as temp_dir:

        temp_path = (
            Path(temp_dir) / f"dataset{extension}"
        )

        total_size = 0

        with temp_path.open("wb") as target:
            while chunk := file.file.read(CHUNK_SIZE):
                total_size += len(chunk)

                if total_size > MAX_FILE_SIZE_BYTES:
                    raise HTTPException(
                        status_code=413,
                        detail="File size exceeds limit.",
                    )

                target.write(chunk)

        if total_size == 0:
            raise HTTPException(
                status_code=400,
                detail="File is empty.",
            )

        try:
            report = analyze_file(
                temp_path,
                engine=engine,
            )

        except ValueError as exc:
            raise HTTPException(
                status_code=422,
                detail="Invalid or unreadable dataset.",
            ) from exc

        report["metadata"]["source"] = filename

        return report
