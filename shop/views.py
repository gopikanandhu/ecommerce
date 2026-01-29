from django.http import HttpResponse

from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.utils.decorators import method_decorator
from django.views import View
from pyexpat.errors import messages
# Create your views here.
from shop.models import Category,Product

from shop.forms import SignupForm, LoginForm,CategoryForm,ProductForm,StockForm
from django.contrib.auth import logout, authenticate,login




#all categories
class CategoryView(View):
    def get(self,request):
        c=Category.objects.all()
        context={'categories':c}
        return render(request,'categories.html',context)
#products of specific categories
class CategoryProducts(View):
    def get(self,request,i):
        c=Category.objects.get(id=i)
        context={'category':c}
        return render(request,'products.html',context)

class Register(View):
    def get(self,request):
        form_instance=SignupForm()
        context={'form':form_instance}
        return render(request,'register.html',context)

    def post(self,request):
        form_instance=SignupForm(request.POST)
        if(form_instance.is_valid()):
            form_instance.save()
        return redirect('shop:userlogin')

class Userlogin(View):
    def get(self,request):
        form_instance=LoginForm()
        context={'form':form_instance}
        return render(request,'userlogin.html',context)

    def post(self,request):
        form_instance=LoginForm(request.POST)
        if(form_instance.is_valid()):
           data=form_instance.cleaned_data
           u=data['username']
           p=data['password']
           user=authenticate(username=u,password=p)

           if user:
               login(request,user)
               return redirect('shop:categories')

           else:
               messages.error(request,'Invalid usercredential')
               return redirect('shop:userlogin')


class Userlogout(View):
    def get(self, request):
        logout(request)
        return redirect('shop:userlogin')

class Detail(View):
    def get(self,request,i):
        p=Product.objects.get(id=i)
        context={'product':p}


        return render(request,'detail.html',context)
from django.utils.decorators import method_decorator
from django.contrib.auth.decorators import login_required

def admin_required(fun):
    def wrapper(request):
        if not request.user.is_superuser:
            return HttpResponse("Admin user only")
        else:
            return fun(request)
    return wrapper

@method_decorator(admin_required,name="dispatch")
@method_decorator(login_required,name='dispatch')
class Addcategory(View):
    def get(self,request):
        form_instance=CategoryForm()
        context={'form':form_instance}
        return render(request,'addcategory.html',context)
    def post(self,request):
        form_instance=CategoryForm(request.POST,request.FILES)
        if(form_instance.is_valid()):
            form_instance.save()
        return render(request,'addcategory.html')


class Addproduct(View):
    def get(self,request):
        form_instance=ProductForm()
        context={'form':form_instance}
        return render(request,'addproduct.html',context)
    def post(self,request):
        form_instance=ProductForm(request.POST,request.FILES)
        if(form_instance.is_valid()):
            form_instance.save()
        return render(request,'addproduct.html')

class Addstock(View):
    def get(self,request,i):
        s=Product.objects.get(id=i)
        form_instance=StockForm(instance=s)#instance=s means:The form is pre-filled with the product’s existing data.Used when editing/updating data.
        context={'form':form_instance}
        return render(request,'addstock.html',context)

    def post(self, request, i):
        s = Product.objects.get(id=i)
        form_instance = StockForm(request.POST, instance=s)
        if (form_instance.is_valid()):
           form_instance.save()
        return redirect('shop:categories')
