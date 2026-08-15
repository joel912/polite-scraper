from pydantic import BaseModel, Field

class BookSchema(BaseModel):
    title: str
    price: float = Field(..., description="Price in GBP as float")
    rating: int = Field(..., ge=1, le=5, description="Rating scale 1 to 5")
    in_stock: bool
    url: str