from decimal import Decimal as DecimalType
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StrictInt, StringConstraints

INT32_MIN = -2147483648
INT32_MAX = 2147483647

TextValue = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=255),
]
IntegerValue = Annotated[StrictInt, Field(ge=INT32_MIN, le=INT32_MAX)]
DecimalValue = Annotated[
    DecimalType,
    Field(max_digits=18, decimal_places=4, allow_inf_nan=False),
]


class RecordBase(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)

    name: TextValue
    age: IntegerValue
    gpa: DecimalValue


class RecordCreate(RecordBase):
    pass


class RecordUpdate(RecordBase):
    pass


class RecordRead(RecordBase):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True, from_attributes=True)

    id: int
