from django.shortcuts import render, redirect
from django.views.generic import ListView, DetailView
from django.contrib.auth import login, logout
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.utils import IntegrityError
from django.core import paginator

from .models import Category, Product, Review, FavoriteProducts, Mail
from .forms import LoginForm, RegistrationForm, ReviewForm, ShippingForm, CustomerForm
from .utils import CartForAuthenticatedUser, get_cart_data

class Index(ListView):
    model = Product
    context_object_name = 'categories'
    extra_context = {'title': 'Главная страница'}
    template_name = 'shop/index.html'
    
    
    def get_queryset(self):
        """ Вывод родительской категории """
        categories = Category.objects.filter(parent=None)
        return categories
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data()
        context['top_products'] = Product.objects.order_by('-watched')[:8]
        return context
    
    
class Subcategories(ListView):
    
    paginate_by = 1
    
    model = Product
    context_object_name = 'products'
    template_name = 'shop/category_page.html'
    
    def get_queryset(self):
        type_field = self.request.GET.get('type')
        if type_field:
            products = Product.objects.filter(category__slug=type_field)
            return products
        
        parent_category = Category.objects.get(slug=self.kwargs['slug'])
        subcategories = parent_category.subcategories.all()
        products = Product.objects.filter(category__in=subcategories).order_by('-watched')
            
        sort_field = self.request.GET.get('sort')
        if sort_field:
            products = products.order_by(sort_field)   
            
        return products
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data()
        parent_category = Category.objects.get(slug=self.kwargs['slug'])
        context['category'] = parent_category
        context['title'] = parent_category.title
        return context
    
class ProductPage(DetailView):
    model = Product
    context_object_name = 'product'
    template_name = "shop/product_page.html"
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data()
        product = Product.objects.get(slug=self.kwargs['slug'])
        context['title'] = product
        products = Product.objects.exclude(slug=self.kwargs['slug']).filter(category=product.category).order_by('-watched')[:5]
        context['products'] = products
        context['reviews'] = Review.objects.filter(product=product.pk).order_by('-pk')
        
        

        
        if self.request.user.is_authenticated:
            context['review_form'] = ReviewForm
        
        return context
    
    
def login_registration(request):
    context = {'title': 'Войти или зарегистрироваться',
               'login_form': LoginForm,
               'reg_form': RegistrationForm}
    
    return render(request, 'shop/login_registration.html', context)

def user_login(request):
    form = LoginForm(data=request.POST)
    if form.is_valid():
        user = form.get_user()
        login(request, user)
        return redirect('index')
    else:
        messages.error(request, "Не верное имя пользователя или пароль")
        return redirect('log_reg')
    
    

def user_logout(request):
    logout(request)
    return redirect('index')



def registration(request):
    form = RegistrationForm(data=request.POST)
    if form.is_valid():
        form.save()
        messages.success(request, "Аккаунт пользователя успешно создан")
        return redirect('log_reg')
    else:
        """ messages.error(request, "Что-то не так") """
        for error in form.errors:
            messages.error(request, form.errors[error].as_text())
        return redirect('log_reg')
    
    
def send_review(request, product_pk):
    form = ReviewForm(data=request.POST)
    if form.is_valid():
        review = form.save(commit=False)
        review.author = request.user
        product = Product.objects.get(pk=product_pk)
        review.product = product
        review.save()
        return redirect('product_page', product.slug)
    else:
        for error in form.errors:
            messages.error(request, form.errors[error].as_text())
        return redirect('product_page', product.slug)
    
def save_favorite_product(request, product_slug):
    if request.user.is_authenticated:
        user = request.user
        product = Product.objects.get(slug=product_slug)
        favorite_products = FavoriteProducts.objects.filter(user=user)
        if product in [i.product for i in favorite_products]:
            fav_product = FavoriteProducts.objects.get(user=user, product=product)
            fav_product.delete()
        else:
            FavoriteProducts.objects.create(user=user, product=product)
            
        next_page = request.META.get('HTTP_REFERER', 'category_detail')
        return redirect(next_page)
    
    
class FavoriteProductView(LoginRequiredMixin, ListView):
    model = FavoriteProducts
    context_object_name = 'products'
    template_name = 'shop/favorite_products.html'
    login_url = 'log_reg'
    
    
    def get_queryset(self):
        favs = FavoriteProducts.objects.filter(user=self.request.user)
        products = [i.product for i in favs]
        return products
    
    
    
def save_subscribers(request):
    email = request.POST.get('email')
    if request.user.is_authenticated:
        user = request.user
    else:
        user = None
    
    if email:
        try:
            Mail.objects.create(mail=email, user=user)
        except IntegrityError:
            messages.error(request, "Вы уже являетесь подписчиком")
    return redirect('index')


def send_mail(request):
    from conf import settings
    from django.core.mail import send_mail
    if request.method == 'POST':
        text = request.POST.get('text')
        mail_list = Mail.objects.all()
        for email in mail_list:
            send_mail(
                subject="У нас новая акция",
                message=text,
                from_email=settings.EMAIL_HOST_USER,
                recipient_list=[email],
                fail_silently=False     
            )
            print(f'Почта отправлена на почту: {email} ------ {bool(send_mail)}')
    context = {'title': 'Спамер'}
    return render(request, 'shop/send_mail.html')



def cart(request):
    cart_info = get_cart_data(request)
    context = {'order': cart_info['order'],
               'order_products': cart_info['order_products'],
               'cart_total_quantity': cart_info['cart_total_quantity'],
               'title': 'Корзина',
               }
    
    return render(request, 'shop/cart.html', context)


def to_cart(request, product_id, action):
    if request.user.is_authenticated:
        CartForAuthenticatedUser(request, product_id, action)
        return redirect('cart')
    else:
        messages.error(request, 'Авторизируйтесь или зарегистрируйтесь, чтобы совершать покупки')
        return redirect('log_reg')
    
    
def checkout(request):
    """ Страница оформления заказов """
    cart_info = get_cart_data(request)
    context = {'order': cart_info['order'],
               'order_products': cart_info['order_products'],
               'cart_total_quantity': cart_info['cart_total_quantity'],
               'cart_total_price': cart_info['cart_total_price'],
               'customer_form': CustomerForm(),
               'shipping_form': ShippingForm(),
               'title': 'Оформление заказа',
               }
    
    return render(request, 'shop/checkout.html', context)