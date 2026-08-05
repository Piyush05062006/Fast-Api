from pydantic import BaseModel, Field,AnyUrl, computed_field, field_validator,model_validator,EmailStr
from typing import Annotated,Literal,Optional,List
from uuid import UUID
from datetime import datetime



class Seller(BaseModel):
    seller_id: UUID
    name: Annotated[
        str,
        Field(
            min_length=2,
            max_length=80,
            title="Seller Name",
            description="Name of the Seller",
            example="Mi Store"
        )
    ]
    email: Annotated[
        EmailStr,
        Field(
            title="Seller Email",
            description="Email address of the Seller",
            example="seller@mistore.com"
        )
    ]
    website: Annotated[
        AnyUrl,
        Field(
            title="Seller Website",
            description="Website of the Seller",
            example="https://mistore.com"
        )
    ]

class Product(BaseModel):
    id:UUID
    sku: Annotated[str, Field(min_length=6, max_length=30, title="SKU", description="Stock Keeping Unit", example="REAL-377GB-095")]
    name:Annotated[
        str,
        Field(
            min_length=3,
            max_length=80,
            title="Product Name",
            description="Name of the product",
            example="Realme 377GB 095"
        ),
    ]
    description:Annotated[
        str,
        Field(max_length=200,description="Description of the product",example="This is a realme 377GB 095 smartphone")
    ]
    category:Annotated[
        str,
        Field(
            min_length=3,
            max_length=50,
            description="Category of the product",
            example="Smartphones"
        ),
    ]
    brand:Annotated[
        str,
        Field(
            min_length=2,
            max_length=50,
            description="Brand of the product",
            example="Realme"
        ),
    ]
    price:Annotated[
        float,
        Field(
            gt=0,
            strict=True,
            description="Price of the product",
        ),
    ]
    currency:Literal["INR"]="INR"
    discount_percent:Annotated[
        int,
        Field(ge=0,le=99,description="Discount percentage on the product",example=10)
    ]=0 #default value is 0

    stock:Annotated[int,Field(ge=0,description="Stock available for the product",example=100)]=0 
    is_active:Annotated[bool,Field(description="Is the product active or not",example=True)]=True 
    rating:Annotated[float,Field(ge=0.0,le=5.0,description="Rating of the product",example=4.5)]=0.0 
    tags:Annotated[
        Optional[List[str]],
        Field(
            default=None,
            max_length=10,
            description="Tags associated with the product",
            example=["smartphone", "android", "realme"],
        ),
    ]
    image_urls:Annotated[
        List[AnyUrl],
        Field(min_len=1,max_length=10,description="At least one image url",example=["https://example.com/image1.jpg","https://example.com/image2.jpg"]),
    ]
    seller: Seller
    created_at:datetime=datetime.now()

    @field_validator("sku", mode="after")
    @classmethod
    def validate_sku_format(cls, value: str):
        if "-" not in value:
            raise ValueError("SKU must contain a hyphen '-'")
        
        last = value.split("-")[-1]
        if not (len(last) == 3 and last.isdigit()):
            raise ValueError(
            "SKU must end with a 3-digit number after the last hyphen '-'"
        )
        return value

    @model_validator(mode="after")
    @classmethod
    def validate_bussiness_rules(cls,model:"Product"):
        if model.stock==0 and model.is_active is True:
            raise ValueError("Product cannot be active if stock is 0")

        if model.discount_percent>0 and model.rating==0:
            raise ValueError("Product with discount must have a rating greater than 0")

        return model

    @computed_field
    @property
    def final_price(self)->float:
        return round(self.price*(1-self.discount_percent/100),2)
    