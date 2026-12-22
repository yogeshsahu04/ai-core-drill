from pydantic import BaseModel, ConfigDict, Field


class MessagePayload(BaseModel):
    # Forbid unexpected columns/keys; trim leading/trailing spaces
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    message_id: str = Field(min_length=1)
    msg_text: str = Field(min_length=1)
    attachment_text: str | None = None