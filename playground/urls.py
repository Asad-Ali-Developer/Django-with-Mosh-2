from django.urls import path
from . import views

# URL Configs
urlpatterns = [
    path('hello/', views.say_hello),
    path('paginated/', views.paginated_products),
    path('common/', views.common_queries),
    path('transaction/', views.transaction_check),
    path('executing-raw-sql-query/', views.executing_raw_sql_query),
    path('exercise1/', views.exercise1),
    path('exercise2/', views.exercise2),
]