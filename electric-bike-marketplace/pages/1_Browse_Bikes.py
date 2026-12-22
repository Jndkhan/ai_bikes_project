import streamlit as st
from services.bike_service import BikeService

st.set_page_config(page_title="Browse Bikes", page_icon="🚲", layout="wide")
st.title("🚲 Browse Electric Bikes")

service = BikeService()
try:
    bikes = service.get_all_bikes()
except Exception as exc:
    st.error(f"Could not load the bike catalogue: {exc}")
    st.stop()

search = st.text_input("Search by bike name, category or description")
category_options = ["All"] + sorted({bike.category for bike in bikes})
selected_category = st.selectbox("Category", category_options)

if search:
    bikes = service.search_bikes(search)
if selected_category != "All":
    bikes = [bike for bike in bikes if bike.category == selected_category]

if not bikes:
    st.info("No bikes match your search.")
else:
    columns = st.columns(3)
    for index, bike in enumerate(bikes):
        with columns[index % 3]:
            with st.container(border=True):
                if bike.image_urls:
                    st.image(bike.image_urls[0], use_container_width=True)
                st.subheader(bike.name)
                st.caption(bike.category)
                st.markdown(f"### ${bike.price:,.2f}")
                st.write(bike.description)
                if bike.quantity > 0:
                    st.success(f"In stock: {bike.quantity}")
                else:
                    st.error("Out of stock")
                if len(bike.image_urls) > 1:
                    with st.expander(f"View all {len(bike.image_urls)} images"):
                        for url in bike.image_urls[1:]:
                            st.image(url, use_container_width=True)
