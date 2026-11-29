class OutOfStock(Exception):
    pass


class Inventory:
    def __init__(self, stock={}):
        self.stock = stock

    def count(self, item):
        return self.stock[item]

    def add(self, item, qty):
        self.stock[item] = self.stock.get(item, 0) + qty

    def remove(self, item, qty):
        have = self.stock.get(item, 0)
        self.stock[item] = have - qty
        if have < qty:
            raise OutOfStock(item)

    def low_stock(self, threshold):
        """Items with count <= threshold, sorted by name."""
        return [k for k, v in self.stock.items() if v < threshold]

    def total_items(self):
        return sum(self.stock.values())
