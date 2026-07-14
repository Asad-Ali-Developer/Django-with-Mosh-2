from django.shortcuts import render
from django.http import HttpResponse
from django.core.exceptions import ObjectDoesNotExist
from django.db.models import Q, F, Value, Func, ExpressionWrapper, DecimalField
from django.db.models.aggregates import Count, Avg, Min, Max
from django.contrib.contenttypes.models import ContentType
from django.db import transaction, connection
from store.models import Product, OrderItem, Order, Customer
from tags.models import TaggedItem 

# Create your views here.

def say_hello(request):
    
    # It will check and return the product otherwise it return 'None'.
    # product = Product.objects.filter(pk=0).first()
    
    # It will return the boolean value.
    # exists = Product.objects.filter(pk=0).exists()
    
    # try:
    #     product = Product.objects.get(pk=0)
    # except ObjectDoesNotExist:
    #     pass
    
    # products = Product.objects.filter(unit_price__gt=20)
    # products = Product.objects.filter(unit_price__gte=20)
    # products = Product.objects.filter(unit_price__lt=20)
    # products = Product.objects.filter(unit_price__lte=20)
    
    # (collection = Table) - (id = forein key in product) - (range = lookup)
    # query_set = Product.objects.filter(collection__id__range=(1, 2, 3))
    
    # To get Range using tuple given
    # query_set = Product.objects.filter(unit_price__range=(20, 30))
    
    # To find the products who contains coffee in the title (Use of 'i' removes case sensitive issues).
    # query_set = Product.objects.filter(title__icontains='coffee')
    
    
    # query_set = Product.objects.filter(title__startswith='coffee')
    # query_set = Product.objects.filter(title__endswith='coffee')
    
    
    # To get lookup on date
    # query_set = Product.objects.filter(last_update__year=2021)
    
    
    # To check null of any field like in the description we can do like this:
    # query_set = Product.objects.filter(description__isnull=True)
    

    # To filter inventory < 10 AND price < 20 - AND 
    # query_set = Product.objects.filter(inventory__lt=10, unit_price__lt=20)
    
    # If this using chaining filters (.filter) - AND
    # query_set = Product.objects.filter(inventory__lt=10).filter(unit_price__lt=20)
    
    # If wanna use the (OR) like inventory < 10 OR price < 20 (Means by passing Q Objects using bitwise operator)
    # query_set = Product.objects.filter(Q(inventory__lt=10) | Q(unit_price__lt=20))
    
    # AND - (~ means NOT)
    # query_set = Product.objects.filter(Q(inventory__lt=10) & ~Q(unit_price__lt=20))
    
    
    # Referrencing Fields using F Objects
    # query_set = Product.objects.filter(inventory=F('unit_price'))
    # query_set = Product.objects.filter(inventory=F('collection__id'))
      
      
    # To sort the products in Ascending Order
    # query_set = Product.objects.order_by('title') # For Ascending
    # query_set = Product.objects.order_by('-title') # For Descending
    
    
    # To get only one
    product = Product.objects.order_by('unit_price')[0] # Order_by return query set
    # product = Product.objects.earliest('unit_price') # earlist return object already
    # product = Product.objects.latest('unit_price') # latest return object already
    
    return render(request, 'hello.html', {'name': 'Asad', 'products': product});


def paginated_products(request):
    
    # 0,1,2,3,4
    # query_set = Product.objects.all()[:5]
    
    # 5,6,7,8,9 - means (LIMIT = 5, OFFSET = 5)
    query_set = Product.objects.all()[5:5]
    
    return render(request, 'hello.html', {'name': 'Asad', 'products': list(query_set)});


def common_queries(request):
    
    # Selecting fields to Query or only returns specific fields
    # query_set = Product.objects.values('id', 'title')
    
    
    # To perform INNER JOIN - This will return list of dictionaries
    # query_set = Product.objects.values('id', 'title', 'collection__title')
    
    # To perform INNER JOIN and return the list of Touples
    # query_set = Product.objects.values_list('id', 'title', 'collection__title')
    
    
    
    # DIFFERENCE BETWEEN 'ONLY' AND 'VALUES'
    # ONLY: It returns instances of product class
    # VALUES: It returns the dictionaries
    
    
    # Deffering Fields
    # query_set = Product.objects.only('id', 'title')
    # Deffers
    # query_set = Product.objects.defer('description')
    
    
    
    # Selecting Related Objects
    # query_set = Product.objects.all(); # Very slow query
    
    # select_related (1) for only one or specific table join
    # query_set = Product.objects.select_related('collection').all() # Very fast
    
    # prefetch_related (n) for 'n' number of joins
    # query_set = Product.objects.prefetch_related('collection').prefetch_related('promotions').all()
    
    
    
    
    # -------------------
    # AGGREGATING OBJECTS
    # -------------------
    
    # result = Product.objects.filter(collection__id=1).aggregate(count=Count('id'), min_price=Min('unit_price')) 



    # ------------------
    # ANNOTATING OBJECTS
    # ------------------
    
    # Expressions: Value, F, Func, Aggregate
    
    # result = Customer.objects.annotate(new_id = Value(True))
    # result = Customer.objects.annotate(new_id=F('id') + 1)
    # result = Customer.objects.annotate(
    #     # concat
    #     full_name=Func(F('first_name'), Value(''), F('last_name'), function='CONCAT')
    # )
    
    
    # Use of ExpressionWrapper Objects
    # discounted_price = ExpressionWrapper(
    #     F('unit_price') * 0.8, output_field=DecimalField()
    # )
    
    # result = Product.objects.annotate(
    #     discounted_price = discounted_price
    # )
    
    
    
    # Querying Generic Relationships
    content_type = ContentType.objects.get_for_model(Product)
    
    query_set = TaggedItem.objects \
        .select_related('tag') \
        .filter(
            content_type=content_type,
            object_id=1
        )
    
    

    # Understanding Queryset Cache
     

    return render(request, 'hello.html', {'name': 'Asad', 'tags': list(query_set)});



# We can use transaction as decorator as well
# @transaction.atomic()
def transaction_check(request):
    
    #...
    
    # Otherwise, if we have to put specific code in the transaction of specific API we will do like this
    
    with transaction.atomic():
        # First save parent
        order = Order();
        order.customer_id = 1 
        order.save()
        
        # Then Childs
        item = OrderItem();
        item.order_id = order.id
        item.product_id = 1
        item.unit_price = 11
        item.save();
    
    
    return render(request, 'hello.html', {'name': 'Asad'});


def executing_raw_sql_query(request):
    
    # One way
    query_set = Product.objects.raw('SELECT * FROM store_product')
    
    
    # Second powerfull way
    # with connection.cursor() as cursor:
    #     cursor.execute('SELECT * FROM store_product')
        
        # If executing stored procedures
        # cursor.callproc('get_customers', [1,2,'a'])
    
    
    
    return render(request, 'hello.html', {'name': 'Asad', 'result' : list(query_set)});
    



# -------------------------

# EXERCISE 1:
# ---------
# Select products that have been ordered
# and sort them by title

def exercise1(request):
    
    # To filter and remove duplicates
    query_set = Product.objects.filter(id__in=OrderItem.objects.values('product_id').distinct()).order_by('title')
    
    return render(request, 'hello.html', {'name': 'Asad', 'products': list(query_set)});
   
# --------------------------------------   


# EXERCISE 2:
# -----------
# Get the Last 5 orders with their customers
# and items (include product).

def exercise2(request):
    
    query_set = Order.objects.select_related('customer_id').order_by('-placed_at')[:5]
    
    return render(request, 'hello.html', {'name': 'Asad', 'orders': list(query_set)});