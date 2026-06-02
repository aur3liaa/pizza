class Product:
    def __init__(self, id, name, unit, price):
        self.id = id; self.name = name; self.unit = unit; self.price = price
class Material:
    def __init__(self, id, name, unit, price):
        self.id = id; self.name = name; self.unit = unit; self.price = price
class Customer:
    def __init__(self, id, name, inn, address, phone, salesman, buyer):
        self.id = id; self.name = name; self.inn = inn; self.address = address; self.phone = phone; self.salesman = salesman; self.buyer = buyer
