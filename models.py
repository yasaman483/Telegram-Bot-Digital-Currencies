from decimal import Decimal
from time import time
from pydantic import BaseModel, Field, ConfigDict, field_validator


class Quote(BaseModel):
    """
    Validate cryptocurrency price information
    """

    model_config = ConfigDict(frozen=True, extra="ignore")

    usd: Decimal = Field(ge=0, allow_inf_nan=False)
    last_updated_at: int = Field(gt=0, strict=True)

    @field_validator("usd", mode="before")
    @classmethod
    def validate_usd(cls, value: object) -> Decimal:
        """
        Validate that the USD price is a valid decimal number.
        :param vlaue: The value to validate.
        :return: The validated Decimal value.
        """
        if type(value) is int:
            return Decimal(value)

        if isinstance(value, Decimal):
            return value

        raise ValueError("Expected an integer or Decimal price.")

    @field_validator("last_updated_at")
    @classmethod
    def validate_timestamp(cls, value: int) -> int:
        """
        Validate that the timestamp is not in the future.
        :param value: The timestamp to validate.
        :return: The validated timestamp.
        """
        if value > int(time()) + 60:
            raise ValueError("Timestamp is in the future.")

        return value
