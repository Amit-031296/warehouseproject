from django.urls import path
from ClientProject.views import(
	LoginView,
	logout_view
)

app_name = 'ClientProject'

urlpatterns = [
	# Login and Logout
	#login url
	path('login',LoginView.as_view(),name="login"),

	#Logout url
	path('logout',logout_view,name="logout_view")
	
]