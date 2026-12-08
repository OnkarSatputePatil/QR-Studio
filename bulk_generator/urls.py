from django.urls import path
from .views import bulk
urlpatterns=[path("",bulk,name="bulk")]
