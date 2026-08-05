import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Product Management System",
    layout="wide"
)

st.title("Product Management System")
st.write("Streamlit frontend connected to FastAPI backend")

st.header("All Products")

if st.button("Load Products"):
    response = requests.get(f"{API_URL}/products")
    
    if response.status_code == 200:
        data = response.json()
        st.write(f"Total products: {data['total']}")
        
        for product in data["items"]:
            st.write("---")
            st.write(f"Name: {product.get('name')}")
            st.write(f"SKU: {product.get('sku')}")
            st.write(f"Price: {product.get('price')}")
            st.write(f"ID: {product.get('id')}")
    else:
        try:
            st.error(response.json().get("detail", "Something went wrong"))
        except Exception:
            st.error("Something went wrong")

st.header("Search Product")

search_name = st.text_input("Enter product name")

if st.button("Search"):
    if search_name.strip():
        response = requests.get(
            f"{API_URL}/products",
            params={"name": search_name.strip()}
        )
        
        if response.status_code == 200:
            data = response.json()
            st.write(f"Found {data['total']} product(s)")
            
            for product in data["items"]:
                st.write("---")
                st.write(f"Name: {product.get('name')}")
                st.write(f"SKU: {product.get('sku')}")
                st.write(f"Price: {product.get('price')}")
                st.write(f"ID: {product.get('id')}")
        else:
            try:
                st.error(response.json().get("detail", "Product not found"))
            except Exception:
                st.error("Product not found")
    else:
        st.warning("Please enter a product name")

st.header("Get Product By ID")

product_id = st.text_input("Enter Product UUID")

if st.button("Get Product"):
    if product_id.strip():
        response = requests.get(f"{API_URL}/products/{product_id.strip()}")
        
        if response.status_code == 200:
            st.json(response.json())
        else:
            try:
                st.error(response.json().get("detail", "Product not found"))
            except Exception:
                st.error("Product not found")
    else:
        st.warning("Please enter a product ID")

st.header("Create Product")

with st.form("create_product_form"):
    sku = st.text_input("SKU")
    name = st.text_input("Product Name")
    price = st.number_input("Price", min_value=0.0, step=1.0)
    
    submit = st.form_submit_button("Create Product")
    
    if submit:
        if not sku.strip() or not name.strip():
            st.warning("SKU and Name are required fields")
        else:
            product_data = {
                "sku": sku.strip(),
                "name": name.strip(),
                "price": price
            }
            
            response = requests.post(f"{API_URL}/products", json=product_data)
            
            if response.status_code in (200, 201):
                st.success("Product created successfully")
                st.json(response.json())
            else:
                try:
                    st.error(response.json().get("detail", "Something went wrong"))
                except Exception:
                    st.error("Something went wrong")

st.header("Delete Product")

delete_id = st.text_input("Product UUID to delete")

if st.button("Delete Product"):
    if delete_id.strip():
        response = requests.delete(f"{API_URL}/products/{delete_id.strip()}")
        
        if response.status_code == 200:
            st.success("Product deleted successfully")
            st.json(response.json())
        else:
            try:
                st.error(response.json().get("detail", "Something went wrong"))
            except Exception:
                st.error("Something went wrong")
    else:
        st.warning("Please enter a product ID")

st.header("Update Product")

with st.form("update_product_form"):
    update_id = st.text_input("Product UUID to update")
    update_sku = st.text_input("New SKU")
    update_name = st.text_input("New Product Name")
    update_price = st.number_input("New Price", min_value=0.0, step=1.0)
    
    update_submit = st.form_submit_button("Update Product")
    
    if update_submit:
        if not update_id.strip():
            st.warning("Please enter a product ID")
        elif not update_sku.strip() or not update_name.strip():
            st.warning("SKU and Name are required fields")
        else:
            updated_data = {
                "sku": update_sku.strip(),
                "name": update_name.strip(),
                "price": update_price
            }
            
            response = requests.put(
                f"{API_URL}/products/{update_id.strip()}",
                json=updated_data
            )
            
            if response.status_code == 200:
                st.success("Product updated successfully")
                st.json(response.json())
            else:
                try:
                    st.error(response.json().get("detail", "Something went wrong"))
                except Exception:
                    st.error("Something went wrong")