from django.urls import path
from . import views

urlpatterns = [
    path('', views.IndexPage.as_view(), name='index_page'),
    path('show/category/<slug:slug>/', views.ShowCategoryView.as_view(), name='show_category_active'),
    path('show/detail/<slug:slug>/', views.DetailPath.as_view(), name='detail_page'),
    path('login/', views.login_view, name='login_path'),
    path('register/', views.register_view, name='register_path'),
    path('logout/', views.logout_view, name='logout_path'),
    path('delete/comment/<int:pk>/', views.delete_comment, name='delete_comment_active'),
    path('show/profile/', views.profile_page, name='profile_page'),
    path('update/profile/', views.ProfileUpdateView.as_view(), name='update_profile_active'),
    path('search/', views.SearchProduct.as_view(), name='search_active'),
    path('active/favorite/<int:pk_product>/', views.favorite_toggle, name='favorite_active'),
    path('show/favorite/', views.favorite_list_view, name='favorite_path'),
    path('show/shop/', views.shop_view, name='shop_page'),
    path('show/contacts/', views.contact_view, name='contacts_page'),
    path('about/', views.AboutPage.as_view(), name='about_page'),

    path('show/cart/', views.cart, name='cart'),
    path('active/to_cart/<int:product_id>/<str:action>/', views.to_cart, name='to_cart'),
    path('show/checkout/', views.checkout, name='checkout'),
    path('payment/', views.payment_view, name='payment'),
    path('success/', views.success_payment, name='success'),
]