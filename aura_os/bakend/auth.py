from pydantic import BaseModel

class QRCheckIn(BaseModel):
    user_name: str
    token: str

class ProductBase(BaseModel):
    name: str
    price: float
    stock: int