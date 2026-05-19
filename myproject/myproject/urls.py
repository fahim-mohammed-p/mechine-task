from django.contrib import admin
from django.urls import path
from users import views

urlpatterns = [

    path('admin/', admin.site.urls),

    path('', views.login_view, name='login'),

    path('dashboard/', views.dashboard_view, name='dashboard'),

    path('admindash/', views.admin_dashboard_view, name='admindash'),

    path('logout/', views.logout_view, name='logout'),

    path('enquiry/', views.enquiry_view, name='enquiry'),

    path('managecategories/', views.manage_categories_view, name='managecategories'),

    path('addcategory/', views.add_category_view, name='addcategory'),

    path('editcategory/', views.edit_category_view, name='editcategory'),

    path('deletecategory/<int:pk>/', views.delete_category_view, name='deletecategory'),

    path('updatestatus/<int:pk>/', views.update_status_view, name='updatestatus'),

    path('individualreport/<int:pk>/', views.individual_report_view, name='individualreport'),

    path('changepassword/', views.change_password_view, name='changepassword'),

    path('exportpdf/', views.export_pdf_view, name='exportpdf'),

    path('admindash/products/', views.manage_products_view, name='manage_products'),
    path('admindash/products/add/', views.add_product_view, name='add_product'),
    path('admindash/products/delete/<int:pk>/', views.delete_product_view, name='delete_product'),
]