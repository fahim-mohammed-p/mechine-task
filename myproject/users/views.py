from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.forms import PasswordChangeForm
from django.http import HttpResponse
from .models import Product, Enquiry, Category
from datetime import datetime
from reportlab.pdfgen import canvas


def login_view(request):
    if request.user.is_authenticated:
        logout(request)

    error = None

    if request.method == 'POST':
        u = request.POST.get('username')
        p = request.POST.get('password')

        if not User.objects.filter(username=u).exists():
            User.objects.create_user(username=u, password=p)

        user = authenticate(username=u, password=p)

        if user is not None:
            login(request, user)

            if user.is_superuser:
                return redirect('admindash')
            else:
                return redirect('dashboard')

        else:
            error = "Invalid Password for this username, bro!"

    return render(request, 'login.html', {'error': error})


@login_required(login_url='login')
def logout_view(request):
    logout(request)
    return redirect('login')


@login_required(login_url='login')
def dashboard_view(request):

    selected_category = request.GET.get('category', 'All')
    categories = Category.objects.all()

    if selected_category == 'All' or not selected_category:
        products = Product.objects.all()
    else:
        products = Product.objects.filter(category__name=selected_category)

    return render(request, 'dashboard.html', {
        'products': products,
        'categories': categories,
        'selected_category': selected_category
    })


@login_required(login_url='login')
def enquiry_view(request):

    if request.method == 'POST':

        product_id = request.POST.get('product_id')
        product = get_object_or_404(Product, id=product_id)

        qty = int(request.POST.get('quantity', 1))
        total_amount = product.price * qty

        Enquiry.objects.create(
            product=product,
            category=product.category,
            name=request.POST.get('name'),
            address=request.POST.get('address'),
            quantity=qty,
            mobile=request.POST.get('mobile'),
            amount=total_amount
        )

        return redirect('dashboard')


@login_required(login_url='login')
def admin_dashboard_view(request):

    if not request.user.is_superuser:
        return redirect('login')

    enquiries = Enquiry.objects.all()

    from_date = request.GET.get('from_date')
    to_date = request.GET.get('to_date')

    if from_date and to_date:
        enquiries = enquiries.filter(enquiry_date__range=[from_date, to_date])

    return render(request, 'admindash.html', {
        'enquiries': enquiries,
        'from_date': from_date,
        'to_date': to_date
    })


@login_required(login_url='login')
def manage_categories_view(request):

    if not request.user.is_superuser:
        return redirect('login')

    categories = Category.objects.all()

    return render(request, 'managecategories.html', {
        'categories': categories
    })


@login_required(login_url='login')
def add_category_view(request):

    if request.method == 'POST':
        name = request.POST.get('name')
        Category.objects.create(name=name)

    return redirect('managecategories')


@login_required(login_url='login')
def edit_category_view(request):

    if request.method == 'POST':

        cat_id = request.POST.get('category_id')

        category = get_object_or_404(Category, id=cat_id)

        category.name = request.POST.get('name')
        category.save()

    return redirect('managecategories')


@login_required(login_url='login')
def delete_category_view(request, pk):

    category = get_object_or_404(Category, id=pk)
    category.delete()

    return redirect('managecategories')


@login_required(login_url='login')
def update_status_view(request, pk):

    if request.method == 'POST':

        enquiry = get_object_or_404(Enquiry, id=pk)

        enquiry.status = request.POST.get('status')
        enquiry.remark = request.POST.get('remark')

        enquiry.save()

    return redirect('admindash')


@login_required(login_url='login')
def individual_report_view(request, pk):

    if not request.user.is_superuser:
        return redirect('login')

    enquiry = get_object_or_404(Enquiry, id=pk)

    return render(request, 'individualreport.html', {
        'enquiry': enquiry
    })


@login_required(login_url='login')
def change_password_view(request):

    error = None

    if request.method == 'POST':

        form = PasswordChangeForm(request.user, request.POST)

        if form.is_valid():

            user = form.save()

            update_session_auth_hash(request, user)

            if request.user.is_superuser:
                return redirect('admindash')

            return redirect('dashboard')

        else:
            error = "Password change failed. Check inputs."

    else:
        form = PasswordChangeForm(request.user)

    template_name = (
        'adminpasswordchange.html'
        if request.user.is_superuser
        else 'passwordchange.html'
    )

    return render(request, template_name, {
        'form': form,
        'error': error
    })


@login_required(login_url='login')
def export_pdf_view(request):

    from_date = request.GET.get('from_date')
    to_date = request.GET.get('to_date')

    enquiries = Enquiry.objects.all()

    if from_date not in [None, ''] and to_date not in [None, '']:
        enquiries = enquiries.filter(
        enquiry_date__range=[from_date, to_date]
    )

    response = HttpResponse(content_type='application/pdf')

    response['Content-Disposition'] = (
        'attachment; filename="enquiryreport.pdf"'
    )

    p = canvas.Canvas(response)

    p.setFont("Helvetica-Bold", 16)
    p.drawString(100, 800, "Enquiry Management Report")

    p.setFont("Helvetica", 10)
    p.drawString(100, 780, f"Generated on: {datetime.now().date()}")

    y = 740

    p.drawString(50, y, "Date")
    p.drawString(130, y, "Category")
    p.drawString(220, y, "Name")
    p.drawString(320, y, "Qty")
    p.drawString(370, y, "Amount")
    p.drawString(450, y, "Status")

    p.line(50, y - 5, 550, y - 5)

    y -= 25

    for eq in enquiries:

        if y < 50:
            p.showPage()
            y = 750

        p.drawString(50, y, str(eq.enquiry_date))
        p.drawString(130, y, eq.category.name[:15])
        p.drawString(220, y, eq.name[:15])
        p.drawString(320, y, str(eq.quantity))
        p.drawString(370, y, f"Rs.{eq.amount}")
        p.drawString(450, y, eq.status)

        y -= 20

    p.showPage()
    p.save()

    return response


@login_required(login_url='login')
def manage_products_view(request):
    if not request.user.is_superuser:
        return redirect('login')
    products = Product.objects.all()
    categories = Category.objects.all()
    return render(request, 'manageproducts.html', {'products': products, 'categories': categories})

@login_required(login_url='login')
def add_product_view(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        price = request.POST.get('price')
        category_id = request.POST.get('category_id')
        image_url = request.POST.get('image_url')
        category = get_object_or_404(Category, id=category_id)
        Product.objects.create(name=name, price=price, category=category, image_url=image_url)
    return redirect('manage_products')

@login_required(login_url='login')
def delete_product_view(request, pk):
    if not request.user.is_superuser:
        return redirect('login')
    product = get_object_or_404(Product, id=pk)
    product.delete()
    return redirect('manage_products')