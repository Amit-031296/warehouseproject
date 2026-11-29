from rest_framework import status
from django.contrib.auth.models import User, Group
from rest_framework.authentication import SessionAuthentication, BasicAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth import authenticate,logout

class LoginView(APIView):
    authentication_classes = []
    permission_classes = []
    
    def post(self, request):
        context = {}
        username = request.data.get('username')
        password = request.data.get('password')
        print(username, password)
        account = authenticate(username=username, password=password)
        if account:
            context['response'] = 'Successfully authenticated.'
            context['pk'] = account.pk
            context['username'] = account.username
            context['password'] = password
            context['role'] = Group.objects.get(user=account).name
            return Response(context, status=status.HTTP_200_OK)
        else:
            context['response'] = 'Error'
            context['error_message'] = 'Invalid credentials'
            return Response(context, status=status.HTTP_400_BAD_REQUEST)
            

def logout_view(request):
    if request.method == "GET":
        logout(request)
        return Response({'response':"user logout"})
