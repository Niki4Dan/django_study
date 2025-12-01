from django.urls import path

from .views import *


urlpatterns = [
    path('', Index.as_view(), name="index"),
    path('category/<slug:slug>/', Subcategories.as_view(), name='category_detail'),
    path('product/<slug:slug>/', ProductPage.as_view(), name="product_page"),
    path('login_registration/', login_registration, name="log_reg"),
    path('login/', user_login, name="login"),
    path('logout/', user_logout, name="logout"),
    path('registration/', registration, name="reg"),
    path('save_review/<int:product_pk>', send_review, name='send_review'),
    path('add_favorite_product/<slug:product_slug>/', save_favorite_product, name="add_favorite"),
    path('user_favorits/', FavoriteProductView.as_view(), name="user_fav"),
    path('save_mail/', save_subscribers, name='subscribes'),
    path('send_mail/', send_mail, name='send_mail'),
    path('cart/', cart, name='cart'),
    path('to_cart/<int:product_id>/<str:action>/', to_cart, name="to_cart"),
    path('checkout/', checkout, name='checkout'),
]