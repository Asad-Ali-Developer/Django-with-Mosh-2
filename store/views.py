from django.shortcuts import get_object_or_404
from django.template.context_processors import request
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.pagination import PageNumberPagination
from store.models import Cart, CartItem, Collection, Product, Review
from store.serializers import (
    AddCartItemSerializer,
    CartItemSerializer,
    UpdateCartItemSerializer,
    AddCartItemSerializer,
    CartItemSerializer,
    CartSerializer,
    ReviewSerializer,
)
from .filters import ProductFilter
from store.pagination import DefaultPagination

# from django.http import HttpResponse
from rest_framework.decorators import api_view, APIView
from rest_framework import status
from rest_framework.response import Response
from .serializers import ProductSerializer, CollectionSerializer
from django.db.models.aggregates import Count
from rest_framework.mixins import (
    CreateModelMixin,
    DestroyModelMixin,
    ListModelMixin,
    RetrieveModelMixin,
)
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView
from rest_framework.viewsets import GenericViewSet, ModelViewSet
from django_filters.rest_framework import DjangoFilterBackend

# Create your views here.


# For creating the collection
def create_collection(request):

    # Another way to save the collection object but it does not provide intellisense
    # collection = Collection(title='Video Games')

    # Initialize Collection Object (Tradition but perfect)
    collection = Collection()

    # Fields
    collection.title = "Video Games"
    collection.featured_product = Product(pk=2)

    # To save in database
    collection.save()

    # Another way to save the collection object but it also does not provide intellisense
    # Collection.objects.create(title='Video Games')

    return render(request, "hello.html", {"name": "Asad"})


# For updating the collection
def update_collection(request):

    # For updation, this will create issues sometimes regarding the updation
    # Initialize Collection Object (Tradition but perfect)
    # collection = Collection(pk=11)

    # Fields
    # collection.title = 'Games'
    # collection.featured_product = None

    # To save in database
    # collection.save()

    # This is the way for better
    Collection.objects.filter(pk=11).update(
        title="Video Games Updated", featured_product=Product(pk=1)
    )

    return render(request, "hello.html", {"name": "Asad"})


# For deleting the collection
def delete_collection(request):

    # One Way
    # collection = Collection(pk=11)
    # collection.delete();

    # Second way
    Collection.objects.filter(pk=11).delete()
    # Collection.objects.filter(id__gt=5).delete()

    return render(request, "hello.html", {"name": "Asad"})


# Now, creating up real API's


@api_view(["GET", "POST"])
def product_list(request):

    if request.method == "GET":
        # Preload 'collection' to fetch or preload
        query_set = Product.objects.select_related("collection").all()
        serializer = ProductSerializer(
            query_set, many=True, context={"request": request}
        )
        return Response(serializer.data)
    elif request.method == "POST":
        serializer = ProductSerializer(data=request.data)

        # One way (Small and Fast)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        print(serializer.validated_data)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

        # Second way
        # if serializer.is_valid():
        #     serializer.validated_data
        #     return Response('Ok')
        # else:
        #     return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["GET", "PUT", "DELETE"])
def product_details(request, id):
    product = get_object_or_404(Product, pk=id)

    if request.method == "GET":
        serializer = ProductSerializer(product)
        return Response(serializer.data)
    elif request.method == "PUT":
        serializer = ProductSerializer(
            product, data=request.data
        )  # ProductSerializer(Instance + requested data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)
    elif request.method == "DELETE":
        if product.orderitem_set.count() > 0:
            return Response(
                {
                    "error": "Product can not be deleted because it is associated with orderitem"
                },
                status=status.HTTP_405_METHOD_NOT_ALLOWED,
            )
        product.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    # New and Best Shortcut way
    # product = get_object_or_404(Product, pk=id)
    # serializer = ProductSerializer(product)
    # return Response(serializer.data)

    # OLD Way
    # try:
    #     product = Product.objects.get(pk=id)
    #     serializer = ProductSerializer(product)
    #     return Response(serializer.data)

    # except Product.DoesNotExist:
    #     return Response(status=status.HTTP_404_NOT_FOUND)


@api_view(["GET", "PUT", "DELETE"])
def collection_detail(request, pk):
    collection = get_object_or_404(
        Collection.objects.annotate(products_count=Count("products"), pk=pk)
    )
    if request.method == "GET":
        serializer = CollectionSerializer(collection)
        return Response(serializer.data)
    elif request.method == "PUT":
        serializer = CollectionSerializer(collection, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)
    elif request.method == "DELETE":
        if collection.products.count() > 0:
            return Response(
                {
                    "error": "Collection can not be deleted because it is associated with the products"
                },
                status=status.HTTP_405_METHOD_NOT_ALLOWED,
            )
        collection.delete()


# COLLECTION APIs


@api_view(["GET", "POST"])
def collection_list(request):
    if request.method == "GET":
        queryset = Collection.objects.annotate(product_count=Count("products"))
        serializer = CollectionSerializer(queryset, many=True)
        return Response(serializer.data)

    elif request.method == "POST":
        serializer = CollectionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


# ----------------------------------------------------------
# Class based api views
# ----------------------------------------------------------


#
class ProductList(ListCreateAPIView):

    # ListCreateAPIView has same built-in functionality for get and post like this below.

    # def get_queryset(self):
    #     return Product.objects.select_related("collection").all()

    # def get_serializer_class(self):
    #     return ProductSerializer

    queryset = Product.objects.select_related("collection").all()

    serializer_class = ProductSerializer

    def get_serializer_context(self):
        return {"context": self.request}

    # Without Mixin
    # -------------
    # def get(self, request):
    #     query_set = Product.objects.select_related("collection").all()
    #     serializer = ProductSerializer(
    #         query_set, many=True, context={"request": request}
    #     )
    #     return Response(serializer.data)

    # def post(self, request):
    #     serializer = ProductSerializer(data=request.data)
    #     serializer.is_valid(raise_exception=True)
    #     serializer.save()
    #     return Response(serializer.data, status=status.HTTP_201_CREATED)


# Product Details API View
class ProductDetails(RetrieveUpdateDestroyAPIView):

    queryset = Product.objects.all()
    serializer_class = ProductSerializer

    # def get(self, request, id):
    #     product = get_object_or_404(Product, pk=id)
    #     serializer = ProductSerializer(product)
    #     return Response(serializer.data)

    # def put(self, request, id):
    #     product = get_object_or_404(Product, pk=id)
    #     serializer = ProductSerializer(
    #         product, data=request.data
    #     )  # ProductSerializer(Instance + requested data)
    #     serializer.is_valid(raise_exception=True)
    #     serializer.save()
    #     return Response(serializer.data, status=status.HTTP_200_OK)

    def delete(self, request, pk):
        product = get_object_or_404(Product, pk=pk)
        if product.orderitem_set.count() > 0:
            return Response(
                {
                    "error": "Product can not be deleted because it is associated with orderitem"
                },
                status=status.HTTP_405_METHOD_NOT_ALLOWED,
            )
        product.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ProductViewSet(ModelViewSet):
    queryset = Product.objects.all()
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]

    filterset_fields = ["collection_id"]

    filterset_class = ProductFilter

    serializer_class = ProductSerializer

    search_fields = ["title", "description"]

    ordering_fields = ["unit_price", "last_update"]

    pagination_class = DefaultPagination

    def query_set(self):
        queryset = Product.objects.all()
        collection_id = self.request.query_params["collection_id"]

        if collection_id is not None:
            queryset.filter(collection_id=collection_id)

        return queryset

    def get_serializer_context(self):
        return {"request": self.request}

    def delete(self, request, pk):
        product = get_object_or_404(Product, pk=pk)
        if product.orderitem_set.count() > 0:
            return Response(
                {
                    "error": "Product can not be deleted because it is associated with orderitem"
                },
                status=status.HTTP_405_METHOD_NOT_ALLOWED,
            )
        product.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


# class CollectionViewSet(ModelViewSet):
#     queryset = Collection.objects.annotate(products_count=Count("products").all())
#     serializer_class = CollectionSerializer

#     def delete(self, request, pk):
#         collection = get_object_or_404(Collection, pk=pk)

#         if collection.products.count() > 0:
#             return Response(
#                 {
#                     "error": "Collection can not be deleted because it is associated with the products"
#                 },
#                 status=status.HTTP_405_METHOD_NOT_ALLOWED,
#             )
#         collection.delete()
#         return Response(status=status.HTTP_204_NO_CONTENT)


class ReviewViewSet(ModelViewSet):
    # query = Review.objects.all();
    serializer_class = ReviewSerializer

    def get_queryset(self):
        return Review.objects.filter(product_id=self.kwargs["product_pk"])

    def perform_create(self, serializer):
        serializer.save(product_id=self.kwargs["product_pk"])


class CartViewSet(
    CreateModelMixin, RetrieveModelMixin, DestroyModelMixin, GenericViewSet
):
    queryset = Cart.objects.prefetch_related("items__product").all()
    serializer_class = CartSerializer


class CartItemViewSet(ModelViewSet):
    # serializer_class = CartItemSerializer
    # These listed methods will always be in the small case.
    http_method_names = ["get", "post", "patch", "delete"]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return AddCartItemSerializer
        elif self.request.method == "PATCH":
            return UpdateCartItemSerializer
        return CartItemSerializer

    def get_serializer_context(self):
        return {"cart_id": self.kwargs["cart_pk"]}

    def get_queryset(self):
        return CartItem.objects.filter(cart_id=self.kwargs["cart_pk"]).select_related(
            "product"
        )
