from pydantic import BaseModel


class NucleusConnectorStatus(BaseModel):
    mode: str
    available: bool
    details: str
