from pydantic import BaseModel, Field, Json


class QueueMessage[T](BaseModel):
    body: Json[T]


class QueueDetails[T](BaseModel):
    message: QueueMessage[T]


class QueueEvent[T](BaseModel):
    details: QueueDetails[T]


class QueueBatch[T](BaseModel):
    messages: list[QueueEvent[T]] = Field(min_length=1)
