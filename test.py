## AUTH

# models.py

from django.db import models
from django.contrib.auth.models import AbstractUser


ROLE_CHOICE = [
    ('ADMIN','ADMIN'),
    ('VIEWER'.VIEWER),
    ('GUEST','GUEST')
]

class User(AbstractUser):
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=40, choices=models.ROLE_CHOICE)
    

class UserProfile(models.Model):
    phone = models.CharField(max_length=20)
    address = models.CharField(max_length=200)
    


# serializer.py
from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password

class UserSerializer(serializers.Serializer):
    class Meta:
        model = User
        fields = '__all__'
    
class LoginSerializer(serializers.Serializer):
    class Meta:
        model = User
        fields = ['id','username','role']
        

class RegisterSerializer(serializers.Serializer):
    password = serializers.CharField(write_only=True)
    
    address = serializers.CharField(write_only=True)
    phone = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = '__all__'
    
    def validate_password(self,value):
        validate_password(value)
        return value
    
    def create(self,validate_data):
        phone = validate_data.pop('phone')
        address = validate_data.pop('address')
        
        user = User(
            validate_data['username'],
            validate_data['role']
        )
        
        user.set_password(validate_data['password'])
        user.save()
                
        UserProfile.objects.create(user=user, phone=phone, address=address)



## views.py

from django.contrib.auth import authenticate
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken, TokenError
from rest_framework.response import Response

def get_user_token(user):
    refresh = RefreshToken.for_user(user)
    
    return {
        'refresh':str(refresh),
        'access':str(refresh.access_token)
    }

class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]
    

class LoginView(APIView):
    serializer_class = LoginSerializer
    permission_classes =[AllowAny]
    
    def post(self,request):
        password = request.data.get('password')
        username = request.data.get('username')
        
        user = authenticate(username=username, password=password)
        
        if user is None:
            return Response(
                {
                    'status':False,
                    'message':'Invalid Credentials'
                },
                status=status.HTTP_400_BAD_REQUEST
            )
    
        tokens = get_user_token(user)
        return Response(
                {
                    'status':True,
                    'message':'Login Succesfully',
                    'token':tokens,
                    'user':UserSerializer(user).data
                },
                status=status.HTTP_200_OK
            )


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self,request):
        refresh_token = request.data.get('refresh')
        
        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
            
            return Response({
                'status':True,
                'message':'Logged out'
            },status=status.HTTP_200_OK)
            
        except TokenError:
            return Response({
                'message':'Invalid Token or Expired'
                
            }, status=status.HTTP_400_BAD_REQUEST)


class ChangePasswordView(APIView):
    permission_classes=[IsAuthenticated]
    
    
    def post(self, request):
        new_password = request.data.get('new_password')
        old_password = request.data.get('old_password')
        
        
        if not request.user.check_password(password=old_password):
            return Response({
                'status':False,
                'message':'Password is Incorect'
            }, status=status.HTTP_400_BAD_REQUEST)
            
        request.user.set_password(password=new_password)
        return Response({
                'message':'Password changed'
            }, status=status.HTTP_200_OK)            
        
        
class ResetPassword(APIView):
    permission_classes = [AllowAny]
    
    def post(self, request):
        username = request.data.get('username')
        new_password = request.data.get('new_password')
        
        user = User.objects.filter(username=username).exists()
        if user is None:
            return Response({
                'message':'User Not Found'
            }, status=status.HTTP_404_NOT_FOUND)
            
        user.set_password(new_password)
        user.save()
        
        return Response({
            'message':'Password Reset Successfully'
        }, status=status.HTTP_200_OK)



## APPLICATIONS

# model
class Job(models.Model):
    primary_key = models.AutoField()
    id = models.UUIDField(unique=True, default=uuid.uuid4)
    title = models.CharField(max_length=200)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    posted_by = models.ForeignKey(User, on_delete=models.CASCADE)
    
class Application(models.Model):
    applicant = models.ForeignKey(User, on_delete=models.CASCADE)
    job = models.ForeignKey(Job,on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    

# serializer.py

class JobSerializer(serializers.Serializer):
    class Meta:
        model = Job
        fields = '__all_'
        

class ApplicationSerializer(serializers.Serializer):
        class Meta:
            model = Application
            fields = '__all_'
    


# views.py

# CRUD JOB

class CreateJobView(APIView):
    serializer_class = JobSerializer
    permission_classes = [IsAuthenticated, IsAdmin]
    
    def post(self, request):
        title = request.data.get('title')
        description = request.data.get('description')
        
        ## input validation
        
        if not title or not description:
            return Response({
                'message':'These are required inputs'
            }, status=status.HTTP_400_BAD_REQUEST)
            
        
        if Job.objects.filter(title=title).first():
            return Response({
                    'message':'Already exist'
                }, status=status.HTTP_409_CONFLICT)
        
        Job.objects.create(
            title=title,
            description=description
        )
        return Response({
                'message':'created'
            }, status=status.HTTP_201_CREATED)
            
        

class UpdateJobView(APIView):
    serializer_classes = JobSerializer
    permission_classes = [IsAuthenticated, IsAdmin]
    
    def put(self,request,id):
        title = request.data.get('title')
        description = request.data.get('description')
        
        #Input validation
        
        if not title or not description:
            return Response({
                'message':'These are required inputs'
            }, status=status.HTTP_400_BAD_REQUEST)
            
        
        job = Job.objects.filter(primary_id=id)    
        if job is None:
             return Response({
                'message':'Not found'
            }, status=status.HTTP_404_NOT_FOUND)

        job.title=title
        job.description=description
        job.save()
        
        return Response({
                'message':'updated'
            }, status=status.HTTP_200_OK)
    
            
            
            
                
    
