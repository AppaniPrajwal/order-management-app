
class OrderStorage:
    def __init__(self):
        self.orders = []
        self.next_id = 1

    def create_order(self, order, username):
        new_order = {
            "id": self.next_id,
            "owner": username,
            **order.model_dump()
        }
        self.orders.append(new_order)
        self.next_id += 1

        return new_order

    def get_all_orders(self, username):
        return [
            order for order in self.orders
            if order["owner"] == username
        ]

    def get_order(self, order_id, username):
        for order in self.orders:
            if (
                order["id"] == order_id
                and order["owner"] == username
            ):
                return order

        return None


storage = OrderStorage()
