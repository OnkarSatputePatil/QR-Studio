from django.urls import path
from . import views
urlpatterns=[path("new/",views.generator,name="generator"),path("history/",views.history,name="history"),path("<int:pk>/",views.detail,name="qr_detail"),path("<int:pk>/favorite/",views.toggle_favorite,name="favorite"),path("<int:pk>/delete/",views.delete,name="delete_qr"),path("<int:pk>/download/<str:fmt>/",views.download,name="download_qr"),path("download-zip/",views.download_zip,name="download_zip"),path("r/<str:code>/",views.dynamic_redirect,name="dynamic_redirect")]
