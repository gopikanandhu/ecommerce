from itertools import product

from django.contrib.auth.decorators import login_required
from django.db.transaction import commit
from django.shortcuts import render, redirect
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from shop.models import Product
from cart.models import Cart,OrderItems

from cart.forms import OrderForm
import uuid
from django.utils.decorators import method_decorator
# Create your views here.
@method_decorator(login_required,name="dispatch")
class AddtoCart(View):
    def get(self,request,i):
        p=Product.objects.get(id=i) #product
        u=request.user #current logged in user
        try:
            c=Cart.objects.get(user=u,product=p)#check whether that product is already placed into cart table by the user
            c.quantity+=1                       #if yes increments its quantity by 1
            c.save()
        except:          #else if product does not exist
            c=Cart.objects.create(user=u,product=p,quantity=1) #creates new record with quantity 1
            c.save()
        return redirect('cart:cartview')

@method_decorator(login_required,name="dispatch")
class CartView(View): #To display cart items selected by the current user
    def get(self,request):
        u=request.user
        c=Cart.objects.filter(user=u)
        total=0
        for i in c:
            total+=i.subtotal()
        context={'cart':c,'total':total}
        return render(request,'cart.html',context)
@method_decorator(login_required,name="dispatch")
class CartDecrement(View) :
    def get(self,request,i):
      try:
        c=Cart.objects.get(id=i)
        if c.quantity>1:
            c.quantity-=1
            c.save()
        else:
            c.delete()
      except:
          pass
      return redirect('cart:cartview')
@method_decorator(login_required,name="dispatch")
class CartDelete(View):
    def get(self, request, i):

     try:
       c = Cart.objects.get(id=i)
       c.delete()
     except:
         pass
     return redirect('cart:cartview')

import razorpay
@method_decorator(login_required,name="dispatch")
class Checkout(View):
    def get(self,request):
        form_instance=OrderForm()
        context={'form':form_instance}
        return render(request,'checkout.html',context)
    def post(self,request):
        print(request.POST)
        form_instance=OrderForm(request.POST)
        if(form_instance.is_valid()):
           o=form_instance.save(commit=False)
           #user
           u =request.user
           o.user=u
            #order amount
           c=Cart.objects.filter(user=u)
           total=0
           for i in c:
               total+=i.subtotal()
           print(total)
           o.amount=int(total)
           o.save()
           if(o.payment_method=='ONLINE'):
               #razorpay client connection
               client=razorpay.Client(auth=('rzp_test_S60IlOEYdAu8yZ','OMVEIhReeqvHJEVsbKjOmA8J'))
               print(client)
               #2 place order
               response_payment=client.order.create(dict(amount=o.amount*100,currency='INR'))
               print(response_payment)
               id=response_payment['id']
               o.order_id=id
               o.save()
               context={'payment':response_payment}
               return render(request, 'payment.html',context)
           else:
               id=uuid.uuid4().hex[:14] # manually creates orderid for order
               o.order_id='order_COD'+id
               o.is_ordered=True
               o.save()
               #Add each product from cart to orderItems table
               for i in c:
                   item=OrderItems.objects.create(order=o,product=i.product,quantity=i.quantity)
                   item.save()
                   item.product.stock -= item.quantity
                   item.product.save()
               c.delete()
           return render(request,'payment.html')


from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from cart.models import Order
from django.contrib.auth.models import User
from django.contrib.auth import login
@method_decorator(csrf_exempt,name="dispatch")
@method_decorator(login_required,name="dispatch")
class  Paymentsuccess(View):
    def post(self,request,i):
        u=User.objects.get(username=i)
        login(request,u)
        print(request.POST)
        #order
        id=request.POST['razorpay_order_id']
        o=Order.objects.get(order_id=id)
        o.is_ordered=True
        o.save()

        #orderitems
        c=Cart.objects.filter(user=request.user)
        for i in c:
            item=OrderItems.objects.create(order=o,product=i.product,quantity=i.quantity)
            item.save()
            item.product.stock-=item.quantity
            item.product.save()
        c.delete()
        #delete cart
        return render(request,'paymentsuccess.html')
@method_decorator(login_required,name="dispatch")
class Yourorders(View):
    def get(self,request):
        o=Order.objects.filter(user=request.user,is_ordered=True)#orders placed by current user

        context={'orders':o}



        return render(request,'yourorders.html',context)