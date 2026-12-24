from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_serializer


class QueryRequest(BaseModel):
    question: str = Field(
        ...,
        max_length=1000,
        examples=["What Windows tool records user actions with annotated screenshots?"],
    )


class QueryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    question: str
    answer: str
    cluster: str | None = None
    latency_ms: float
    created_at: datetime

    @field_serializer("created_at")
    def format_datetime(self, value: datetime) -> str:
        return value.strftime("%d/%m/%Y %H:%M:%S")
