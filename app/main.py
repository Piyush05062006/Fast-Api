from fastapi import FastAPI, HTTPException, Query, Path, Request
from services.products import (
    get_all_products,
    add_product,
    remove_product,
    change_product
)
from schema.product import Product
from uuid import UUID, uuid4
from datetime import datetime

app = FastAPI()


@app.middleware("http")
async def lifecycle(request: Request, call_next):
    print("Before request")
    response = await call_next(request)
    print("After request")
    return response


@app.get("/", response_model=dict)
def root():
    return {"message": "Welcome to FastAPI"}


@app.get("/products", response_model=dict)
def list_products(
    name: str = Query(
        default=None,
        min_length=1,
        max_length=50,
        description="Search by product name (case insensitive)"
    ),
    sort_by_price: bool = Query(
        default=False,
        description="Sort products by price"
    ),
    order: str = Query(
        default="asc",
        description="Order of sorting, can be 'asc' or 'desc'"
    ),
    limit: int = Query(
        default=10,
        ge=1,
        le=100,
        description="Limit the number of products returned"
    )
):
    products = get_all_products()

    if name:
        needle = name.strip().lower()
        products = [
            p for p in products
            if needle in p.get("name", "").lower()
        ]

    if not products:
        raise HTTPException(
            status_code=404,
            detail=f"No products found matching '{name}'"
        )

    if sort_by_price:
        reverse = order == "desc"
        products = sorted(
            products,
            key=lambda p: p.get("price", 0),
            reverse=reverse
        )

    total = len(products)
    products = products[:limit]

    return {
        "total": total,
        "items": products
    }


@app.get("/products/{product_id}", response_model=dict)
def get_product_by_id(
    product_id: UUID = Path(
        ...,
        description="UUID of the product"
    )
):
    products = get_all_products()

    product = [
        p for p in products
        if str(product_id) == p.get("id")
    ]

    if not product:
        raise HTTPException(
            status_code=404,
            detail=f"Product with id {product_id} not found"
        )

    return product[0]


@app.post("/products", status_code=201)
def create_product(product: Product):
    product_dict = product.model_dump(mode="json")

    product_dict["id"] = str(uuid4())
    product_dict["created_at"] = datetime.utcnow().isoformat() + "Z"

    try:
        add_product(product_dict)
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    return product_dict


@app.delete("/products/{product_id}")
def delete_product(
    product_id: UUID = Path(
        ...,
        description="UUID of the product"
    )
):
    try:
        return remove_product(str(product_id))
    except ValueError as e:
        raise HTTPException(
            status_code=404,
            detail=str(e)
        )


@app.put("/products/{product_id}")
def update_product(
    product_id: UUID,
    updated_product: Product
):
    updated_product_dict = updated_product.model_dump(mode="json")

    try:
        updated_product = change_product(
            str(product_id),
            updated_product_dict
        )
    except ValueError as e:
        raise HTTPException(
            status_code=404,
            detail=str(e)
        )

    return updated_product