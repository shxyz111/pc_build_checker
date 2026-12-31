from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("accounts/signup/", views.signup, name="signup"),
    path("components/", views.component_list, name="component_list"),
    path("my-builds/", views.my_builds, name="my_builds"),
    path("builds/new/", views.build_create, name="build_create"),
    path("builds/<int:pk>/", views.build_detail, name="build_detail"),
    path("builds/<int:pk>/add-item/", views.build_add_item, name="build_add_item"),
    path("builds/<int:pk>/remove-item/<int:item_pk>/", views.build_remove_item, name="build_remove_item"),
]
