from django.contrib.auth.password_validation import validate_password
from. models import User

def validate_password(self,value):
    validate_password(value)
    return value

def create(self,validate_data):
    phone= validate_data.pop('phone')   
    address= validate_data.pop('address')
    
    user =User(
        username= validate_data['username'],
        role= validate_data['role']
               )
    user.set_password(validate_data['password'])
    user.save()
    
    UserProfile.object.create(user=user, phone=phone, address=address)
    return user