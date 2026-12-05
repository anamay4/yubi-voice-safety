
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from src.engine.analyzer import VoiceSafetyAnalyzer
from src.database.db import SessionLocal
from src.database.models import AuditRecord


app = FastAPI(
    title="Yubi Voice Safety API",
    description="API for auditing AI voice-agent conversations.",
    version="1.0.0",
)

analyzer = VoiceSafetyAnalyzer()


class TranscriptMessage(BaseModel):
    speaker: str = Field(min_length=1)
    text: str


class AnalyzeRequest(BaseModel):
    call_id: str = Field(min_length=1, max_length=100)
    transcript: list[TranscriptMessage]


# Database dependency.
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


@app.get("/")
def home():
    return {"message": "Yubi Voice Safety API is running"}


@app.post("/analyze")
def analyze_call(
    request: AnalyzeRequest,
    db: Session = Depends(get_db),
):
    transcript = [
        message.model_dump()
        for message in request.transcript
    ]

    result = analyzer.analyze(transcript)

    try:
        existing_record = (
            db.query(AuditRecord)
            .filter(AuditRecord.call_id == request.call_id)
            .first()
        )

        if existing_record:
            raise HTTPException(
                status_code=409,
                detail="This call ID has already been analyzed.",
            )

        record = AuditRecord(
            call_id=request.call_id,
            status=result["status"],
            risk_score=result["risk_score"],
            total_messages=len(transcript),
            violations_found=result["violations_found"],
            violations=result["violations"],
        )

        db.add(record)
        db.commit()

        return {
            "call_id": request.call_id,
            **result,
            "saved_to_database": True,
        }

    except HTTPException:
        db.rollback()
        raise

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="This call ID has already been analyzed.",
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to save audit record.",
        )


@app.get("/audits")
def get_audits(db: Session = Depends(get_db)):
    records = (
        db.query(AuditRecord)
        .order_by(AuditRecord.id.desc())
        .all()
    )

    return [
        {
            "call_id": record.call_id,
            "status": record.status,
            "risk_score": record.risk_score,
            "total_messages": record.total_messages,
            "violations_found": record.violations_found,
            "violations": record.violations,
            "created_at": record.created_at,
        }
        for record in records
    ]
