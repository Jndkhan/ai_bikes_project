from firebase_admin import firestore
from config.firebase_config import FirebaseConfig
from models.bike import Bike


class BikeService:
    COLLECTION = "electric_bikes"

    def __init__(self):
        self.collection = FirebaseConfig.get_firestore().collection(self.COLLECTION)

    def add_bike(self, bike: Bike) -> str:
        data = bike.to_dict()
        data["created_at"] = firestore.SERVER_TIMESTAMP
        data["updated_at"] = firestore.SERVER_TIMESTAMP
        doc_ref = self.collection.document()
        doc_ref.set(data)
        return doc_ref.id

    def get_all_bikes(self) -> list[Bike]:
        docs = self.collection.order_by("name").stream()
        return [Bike.from_dict(doc.to_dict(), doc.id) for doc in docs]

    def get_bike(self, bike_id: str) -> Bike | None:
        doc = self.collection.document(bike_id).get()
        return Bike.from_dict(doc.to_dict(), doc.id) if doc.exists else None

    def update_bike(self, bike_id: str, bike: Bike) -> None:
        data = bike.to_dict()
        data["updated_at"] = firestore.SERVER_TIMESTAMP
        self.collection.document(bike_id).update(data)

    def delete_bike(self, bike_id: str) -> None:
        self.collection.document(bike_id).delete()

    def search_bikes(self, keyword: str) -> list[Bike]:
        keyword = keyword.casefold().strip()
        if not keyword:
            return self.get_all_bikes()
        return [
            bike for bike in self.get_all_bikes()
            if keyword in bike.name.casefold()
            or keyword in bike.description.casefold()
            or keyword in bike.category.casefold()
        ]
