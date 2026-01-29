from django.db import models

# Create your models here.

class Category(models.Model):
    name=models.CharField(max_length=111)
    description=models.TextField()
    image=models.ImageField(upload_to='category')

    def __str__(self):
        return self.name

class Product(models.Model):
    name=models.CharField(max_length=50)
    description = models.TextField()
    image = models.ImageField(upload_to='products')
    price=models.DecimalField(max_digits=10,decimal_places=2)
    stock=models.IntegerField()
    available=models.BooleanField(default=True)
    category =models.ForeignKey(Category,on_delete=models.CASCADE,related_name='products')
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)
    def __str__(self):
        return self.name
