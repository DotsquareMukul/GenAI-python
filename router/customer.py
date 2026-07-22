# from fastapi import APIRouter, Depends, HTTPException
# from sqlalchemy.orm import Session

# from database import get_db
# from models import Customer
# from schemas.customer import (
#     CustomerCreate,
#     CustomerUpdate,
#     CustomerResponse
# )

# router = APIRouter(
#     prefix="/customers",
#     tags=["Customers"]
# )


# @router.post("/", response_model=CustomerResponse)
# def create_customer(
#     customer: CustomerCreate,
#     db: Session = Depends(get_db)
# ):
#     existing = db.query(Customer).filter(
#         Customer.email == customer.email
#     ).first()

#     if existing:
#         raise HTTPException(
#             status_code=400,
#             detail="Email already exists"
#         )

#     new_customer = Customer(
#        name=customer.name,
#         email=customer.email,
#         phone=customer.phone,
#         address=customer.address,
#         city=customer.city,
#     )

#     db.add(new_customer)
#     db.commit()
#     db.refresh(new_customer)

#     return new_customer


# @router.get("/", response_model=list[CustomerResponse])
# def get_customers(
#     db: Session = Depends(get_db)
# ):
#     return db.query(Customer).all()


# @router.get("/{customer_id}", response_model=CustomerResponse)
# def get_customer(
#     customer_id: int,
#     db: Session = Depends(get_db)
# ):
#     customer = db.query(Customer).filter(
#         Customer.id == customer_id
#     ).first()

#     if not customer:
#         raise HTTPException(
#             status_code=404,
#             detail="Customer not found"
#         )

#     return customer


# @router.put("/{customer_id}", response_model=CustomerResponse)
# def update_customer(
#     customer_id: int,
#     customer: CustomerUpdate,
#     db: Session = Depends(get_db)
# ):
#     existing = db.query(Customer).filter(
#         Customer.id == customer_id
#     ).first()

#     if not existing:
#         raise HTTPException(
#             status_code=404,
#             detail="Customer not found"
#         )
#     existing.name=customer.name
#     existing.email = customer.email
#     existing.phone = customer.phone
#     existing.address = customer.address
#     existing.city = customer.city

#     db.commit()
#     db.refresh(existing)

#     return existing


# @router.delete("/{customer_id}")
# def delete_customer(
#     customer_id: int,
#     db: Session = Depends(get_db)
# ):
#     customer = db.query(Customer).filter(
#         Customer.id == customer_id
#     ).first()

#     if not customer:
#         raise HTTPException(
#             status_code=404,
#             detail="Customer not found"
#         )

#     db.delete(customer)
#     db.commit()

#     return {
#         "message": "Customer deleted successfully"
#     }