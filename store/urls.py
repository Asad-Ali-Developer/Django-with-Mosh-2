from django.urls import include, path
from . import views

# from rest_framework.routers import SimpleRouter
# from rest_framework.routers import DefaultRouter
from rest_framework_nested import routers
from pprint import pprint

router = routers.DefaultRouter()

router.register("products", views.ProductViewSet)

router.register("carts", views.CartViewSet)


# Nested Route for the Products 
# -----------------------------

products_router = routers.NestedDefaultRouter(router, 'products', lookup='product')
products_router.register('reviews', views.ReviewViewSet, basename='product-reviews')


# Nested Routers for the CartItem
# -------------------------------

carts_router = routers.NestedDefaultRouter(router, 'carts', lookup='cart')
carts_router.register('items', views.CartItemViewSet, basename='cart-items-detail')


pprint(router.urls)

# URL Patterns
# urlpatterns = [
#     path('create-collection/', views.create_collection),
#     path('update-collection/', views.update_collection),
#     path('delete-collection/', views.delete_collection),
# ]


urlpatterns = router.urls + products_router.urls + carts_router.urls

# urlpatterns = [
#     path('', include(router.urls))
# ]

# URLConf
# urlpatterns = [
#     # path("products/", views.ProductList.as_view()),
#     path("product/<int:pk>/", views.ProductDetails.as_view()),
#     path("collection/<int:pk>/", views.collection_detail, name="collection-detail"),
# ]
