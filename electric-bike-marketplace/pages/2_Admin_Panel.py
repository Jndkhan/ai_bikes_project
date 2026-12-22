import streamlit as st
from models.bike import Bike
from services.bike_service import BikeService
from services.storage_service import StorageService
from services.groq_service import GroqService
from utils.auth import AdminAuth

st.set_page_config(page_title="Admin Panel", page_icon="⚙️", layout="wide")
st.title("⚙️ Bike Inventory Admin")

if not AdminAuth.login():
    st.stop()

if st.button("Log out", key="admin_logout"):
    AdminAuth.logout()

bike_service = BikeService()
storage_service = StorageService()
tab_add, tab_manage = st.tabs(["Add bike", "Manage inventory"])

with tab_add:
    st.subheader("Add a new electric bike")
    with st.form("add_bike_form", clear_on_submit=True):
        name = st.text_input("Bike name")
        category = st.selectbox("Category", ["Mountain", "City", "Folding", "Sports", "Cargo", "Other"])
        price = st.number_input("Price (USD)", min_value=0.0, step=10.0, format="%.2f")
        quantity = st.number_input("Quantity", min_value=0, step=1)
        description = st.text_area("Description")
        images = st.file_uploader(
            "Bike images (JPG, PNG or WEBP)",
            type=["jpg", "jpeg", "png", "webp"],
            accept_multiple_files=True,
        )
        submitted = st.form_submit_button("Save bike", use_container_width=True)

    if submitted:
        if not name.strip() or not description.strip() or not images:
            st.error("Bike name, description and at least one image are required.")
        else:
            uploaded_urls = []
            try:
                for image in images:
                    uploaded_urls.append(storage_service.upload_image(image))
                bike_id = bike_service.add_bike(
                    Bike(
                        name=name,
                        price=price,
                        quantity=quantity,
                        description=description,
                        image_urls=uploaded_urls,
                        category=category,
                    )
                )
                st.success(f"Bike saved. Document ID: {bike_id}")
                st.rerun()
            except Exception as exc:
                for url in uploaded_urls:
                    try:
                        storage_service.delete_image(url)
                    except Exception:
                        pass
                st.error(f"Could not save bike: {exc}")

    with st.expander("Generate a description with Groq AI"):
        ai_name = st.text_input("Bike name for AI description", key="ai_bike_name")
        ai_category = st.selectbox(
            "Bike category for AI", ["Mountain", "City", "Folding", "Sports", "Cargo", "Other"],
            key="ai_bike_category",
        )
        if st.button("Generate description"):
            if not ai_name.strip():
                st.warning("Enter a bike name first.")
            else:
                try:
                    generated = GroqService().generate_description(ai_name, ai_category)
                    st.text_area("Generated description (copy into the form above)", generated, height=160)
                except Exception as exc:
                    st.error(f"Groq request failed: {exc}")

with tab_manage:
    st.subheader("Existing inventory")
    try:
        bikes = bike_service.get_all_bikes()
    except Exception as exc:
        st.error(f"Could not load inventory: {exc}")
        st.stop()

    if not bikes:
        st.info("No bikes have been added yet.")
    for bike in bikes:
        with st.expander(f"{bike.name} — ${bike.price:,.2f}"):
            if bike.image_urls:
                st.image(bike.image_urls[0], width=220)
            with st.form(f"edit_{bike.bike_id}"):
                new_name = st.text_input("Name", value=bike.name)
                categories = ["Mountain", "City", "Folding", "Sports", "Cargo", "Other"]
                current_category = bike.category if bike.category in categories else "Other"
                new_category = st.selectbox(
                    "Category", categories, index=categories.index(current_category),
                    key=f"category_{bike.bike_id}",
                )
                new_price = st.number_input(
                    "Price (USD)", min_value=0.0, value=float(bike.price),
                    step=10.0, format="%.2f", key=f"price_{bike.bike_id}",
                )
                new_quantity = st.number_input(
                    "Quantity", min_value=0, value=int(bike.quantity),
                    step=1, key=f"quantity_{bike.bike_id}",
                )
                new_description = st.text_area(
                    "Description", value=bike.description, key=f"description_{bike.bike_id}",
                )
                replacement_images = st.file_uploader(
                    "Optional: upload replacement images (replaces current gallery)",
                    type=["jpg", "jpeg", "png", "webp"],
                    accept_multiple_files=True,
                    key=f"images_{bike.bike_id}",
                )
                save = st.form_submit_button("Update bike")

            if save:
                if not new_name.strip() or not new_description.strip():
                    st.error("Name and description are required.")
                else:
                    new_urls = []
                    try:
                        if replacement_images:
                            for image in replacement_images:
                                new_urls.append(storage_service.upload_image(image))
                            image_urls = new_urls
                        else:
                            image_urls = bike.image_urls

                        bike_service.update_bike(
                            bike.bike_id,
                            Bike(
                                name=new_name,
                                price=new_price,
                                quantity=new_quantity,
                                description=new_description,
                                image_urls=image_urls,
                                category=new_category,
                            ),
                        )
                        if replacement_images:
                            for old_url in bike.image_urls:
                                try:
                                    storage_service.delete_image(old_url)
                                except Exception:
                                    pass
                        st.success("Bike updated successfully.")
                        st.rerun()
                    except Exception as exc:
                        for url in new_urls:
                            try:
                                storage_service.delete_image(url)
                            except Exception:
                                pass
                        st.error(f"Update failed: {exc}")

            st.warning("Deleting a bike also attempts to delete its stored images.")
            confirm = st.checkbox("I understand this deletion cannot be undone.", key=f"confirm_{bike.bike_id}")
            if st.button("Delete bike", key=f"delete_{bike.bike_id}", disabled=not confirm):
                try:
                    bike_service.delete_bike(bike.bike_id)
                    for url in bike.image_urls:
                        try:
                            storage_service.delete_image(url)
                        except Exception as image_exc:
                            st.warning(f"Bike record deleted, but an image could not be deleted: {image_exc}")
                    st.success("Bike deleted.")
                    st.rerun()
                except Exception as exc:
                    st.error(f"Delete failed: {exc}")
