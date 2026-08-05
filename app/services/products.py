import json
from pathlib import Path
from typing import List, Dict
DATA_FILE=Path("C:\\Users\\Piyush Agarwal\\OneDrive\\Desktop\\learning\\fastapi\\fastapi-ecommerce\\app\\data\\dummy.json")

def load_products() ->  List[Dict]:
    if not DATA_FILE.exists():
        return []
    with open(DATA_FILE, "r",encoding="utf-8") as file:
        return json.load(file)

def get_all_products()->List[Dict]:
    return load_products()

def save_products(products:List[Dict])->None:
    with open(DATA_FILE,"w",encoding="utf-8") as file:
        json.dump(products,file,indent=2,ensure_ascii=False)

def add_product(product:Dict)->Dict:
    products=get_all_products()
    if any(p["sku"]==product["sku"] for p in products):
        raise ValueError(f"Product with SKU {product['sku']} already exists")
    products.append(product)
    save_products(products)
    return product

def remove_product(id:str)->str:
    products=get_all_products()
    product=[p for p in products if p["id"]==id]
    if not product:
        raise ValueError(f"Product with ID {id} not found")
    products.remove(product[0])
    save_products(products)
    return {"message":f"Product with ID {id} deleted successfully"}


def change_product(id:str,updated_product:Dict)->Dict:
    products=get_all_products()
    product=[p for p in products if p["id"]==id]
    if not product:
        raise ValueError(f"Product with ID {id} not found")
    index=products.index(product[0])
    products[index].update(updated_product)
    save_products(products)
    return products[index]