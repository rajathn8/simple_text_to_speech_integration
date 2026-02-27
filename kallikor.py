

class Employee:
    more_age = 2

    def __init__(self,name,age,region):
        self.name = name
        self.age = age
        self.region = region

    def full_name(self):
        return self.name + self.region
    
    def increase_age(self):
        self.age = self.age + self.more_age
    
    def __repr__(self):
        #unamgigous repr of object for devs
        return "message for developer"
    
    def __str__(self):
        # repr is a fall back
        return "message for user"
    
    def __add__(self,other):
        return self.age + other.age