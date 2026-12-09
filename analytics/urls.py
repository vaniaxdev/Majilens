
from django.urls import path
from . import views

urlpatterns = [
    path(
        'water-calculator/',
        views.water_expenditure_calculator,
        name='water_calculator'
    ),
    path(
         'dashboard/',
         views.dashboard,
         name='dashboard'
    ),

]
