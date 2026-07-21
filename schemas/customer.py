from pydantic import BaseModel, EmailStr


class CustomerBase(BaseModel):
    name:str
    email: EmailStr
    phone: str
    address: str
    city: str


class CustomerCreate(CustomerBase):
    pass


class CustomerUpdate(CustomerBase):
    pass


class CustomerResponse(CustomerBase):
    id: int

    class Config:
        from_attributes = True