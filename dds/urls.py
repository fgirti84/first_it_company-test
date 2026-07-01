from django.urls import path
from . import views

urlpatterns = [
    path("", views.record_list, name="record_list"),
    path("create/", views.record_create, name="record_create"),
    path("edit/<int:pk>/", views.record_edit, name="record_edit"),
    path("delete/<int:pk>/", views.record_delete, name="record_delete"),

    path("ajax/subcategories/", views.get_subcategories_by_category, name="get_subcategories"),

    path("directories/", views.directories, name="directories"),
    path("directories/create/<str:model_name>/", views.directory_create, name="directory_create"),
    path("directories/edit/<str:model_name>/<int:pk>/", views.directory_edit, name="directory_edit"),
    path("directories/delete/<str:model_name>/<int:pk>/", views.directory_delete, name="directory_delete"),
]