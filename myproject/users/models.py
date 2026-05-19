from django.db import models

class Product(models.Model):
    CATEGORY_CHOICES = [
        ('Electronics', 'Electronics'),
        ('Clothing', 'Clothing'),
        ('Footwear', 'Footwear'),
    ]
    name = models.CharField(max_length=255)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    image_url = models.URLField(max_length=500)  # Direct internet image url link kodukkaam

    def __str__(self):
        return self.name

class Enquiry(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    address = models.TextField()
    quantity = models.IntegerField(default=1)
    mobile = models.CharField(max_length=15)

    def __str__(self):
        return f"Enquiry for {self.product.name} by {self.name}"
    


    from django.db import models

class Category(models.Model):
    name = models.CharField(max_length=255)

    def __str__(self):
        return self.name

class Product(models.Model):
    name = models.CharField(max_length=255)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    image_url = models.URLField(max_length=500)

    def __str__(self):
        return self.name

class Enquiry(models.Model):
    STATUS_CHOICES = [
        ('Not Contacted', 'Not Contacted'),
        ('Contacted', 'Contacted'),
    ]
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    address = models.TextField()
    quantity = models.IntegerField(default=1)
    mobile = models.CharField(max_length=15)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    enquiry_date = models.DateField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Not Contacted')
    remark = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.name} - {self.product.name}"