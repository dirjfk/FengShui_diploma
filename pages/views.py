import stripe
from django.conf import settings
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, logout, authenticate
from django.views.generic.edit import UpdateView, FormMixin
from django.urls import reverse_lazy, reverse
from django.views.generic import ListView, DetailView
from django.db.models import Q
from stripe import Product

from .utils import get_cart_data, CartForAuthenticatedUser
from .forms import ShippingAddressForm, CommentForm, LoginForm, RegisterForm, ProfileUpdate, ContactForm
from .models import Categories, Products, Comments, Profile, Favorite, HistoryOrder, ContactMessage


class IndexPage(ListView):
    model = Products
    context_object_name = 'products'
    template_name = 'index.html'
    paginate_by = 6
    extra_context = {
        'categories': Categories.objects.all(),
        'title': 'Главная страница'
    }


class ShowCategoryView(IndexPage):
    def get_queryset(self):
        category = Categories.objects.get(slug=self.kwargs['slug'])
        return Products.objects.filter(category=category)

    def get_context_data(self, *, object_list=None, **kwargs):
        context = super().get_context_data()
        context['title'] = f'Продукты категории: {Categories.objects.get(slug=self.kwargs["slug"])}'
        return context


class SearchProduct(IndexPage):
    def get_queryset(self):
        query = self.request.GET.get('q')
        return Products.objects.filter(
            Q(name__iregex=query) | Q(name__icontains=query)
        )


class DetailPath(FormMixin, DetailView):
    model = Products
    template_name = 'detail.html'
    context_object_name = 'product'
    slug_url_kwarg = 'slug'
    form_class = CommentForm

    def get_success_url(self):
        return self.request.path

    def get_context_data(self, **kwargs):
        context = super().get_context_data()
        context['form'] = self.get_form()
        context['title'] = f'Продукт {self.object.name}'
        context['comments'] = Comments.objects.filter(product=self.object)
        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        form = self.get_form()
        if form.is_valid():
            comment = form.save(commit=False)
            comment.product = self.object
            comment.author = self.request.user
            comment.save()
            return redirect(self.get_success_url())

        return self.form_invalid(form)


def shop_view(request):
    category_slug = request.GET.get('category', 'all')

    if category_slug == 'all':
        products_list = Products.objects.all()
    else:
        products_list = Products.objects.filter(category__slug=category_slug)

    paginator = Paginator(products_list, 3)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    categories = Categories.objects.all()

    return render(request, 'shop.html', {
        'products': page_obj.object_list,
        'page_obj': page_obj,
        'categories': categories,
        'current_category': category_slug,
        'title': 'Shop',
    })


class AboutPage(ListView):
    model = Products
    context_object_name = 'products'
    template_name = 'about.html'
    paginate_by = 3
    extra_context = {
        'categories': Categories.objects.all(),
        'title': 'О нас',
    }


def contact_view(request):
    form = ContactForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()

    return render(request, 'contacts.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('index_page')

    form = LoginForm(request.POST or None)
    error_message = None  # сюда будем записывать ошибку

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        # Проверяем, существует ли пользователь
        user_exists = User.objects.filter(username=username).exists()
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('index_page')
        else:
            if not user_exists:
                error_message = 'Неправильный логин'
            else:
                error_message = 'Неправильный пароль'

    return render(request, 'login.html', {'form': form, 'title': 'Вход', 'error_message': error_message})


def register_view(request):
    if request.user.is_authenticated:
        return redirect('index_page')
    else:
        if request.method == 'POST':
            form = RegisterForm(data=request.POST)
            if form.is_valid():
                user = form.save()
                profile = Profile.objects.create(user=user)
                profile.save()
                return redirect('index_page')
            else:
                context = {
                    'title': 'Регистрация',
                    'form': form
                }
                return render(request, 'register.html', context)
        else:
            form = RegisterForm()
            context = {
                'title': 'Регистрация',
                'form': form
            }
            return render(request, 'register.html', context)


def logout_view(request):
    logout(request)
    return redirect('index_page')


def delete_comment(request, pk):
    comment = Comments.objects.get(pk=pk)
    comment.delete()

    return redirect('detail_page', comment.product.slug)


def profile_page(request):
    user = request.user
    profile = Profile.objects.get(user=user)
    form = ProfileUpdate(instance=profile)

    context = {
        'title': f'Профиль: {user.username}',
        'profile': profile,
        'form': form
    }
    return render(request, 'profile.html', context=context)


# UpdateView -> класс для изменения объекта
class ProfileUpdateView(UpdateView):
    model = Profile  # Модель, с которой работает форма
    form_class = ProfileUpdate  # Форма, которая будет отображаться
    success_url = reverse_lazy('profile_page')  # Куда перейти после успешного сохранения
    template_name = 'pages/profile.html'

    # Метод, который возвращает объект профиля текущего пользователя
    def get_object(self, queryset=None):
        return get_object_or_404(Profile, user=self.request.user)


def favorite_list_view(request):
    if request.user.is_authenticated:
        user = request.user
        favorite_products = Products.objects.filter(favorite__auth=user)
    else:
        favorite_products = Products.objects.none()

    return render(request, 'favorites.html', {'title': 'Избранное', 'favorites': favorite_products})


def favorite_toggle(request, pk_product):
    if request.user.is_authenticated:
        user = request.user
        exists = Favorite.objects.filter(auth=user, product_id=pk_product).exists()
        if exists:
            Favorite.objects.filter(auth=user, product_id=pk_product).delete()
        else:
            Favorite.objects.create(auth=user, product_id=pk_product)
    # Возврат на ту же страницу
    return redirect(request.META.get('HTTP_REFERER', '/'))


def cart(request):
    cart_info = get_cart_data(request)

    context = {
        'title': 'Корзина',
        'order': cart_info['order'],
        'products': cart_info['products']
    }
    return render(request, 'cart.html', context)


def to_cart(request, product_id, action):
    if request.user.is_authenticated:
        CartForAuthenticatedUser(request, product_id, action)
        return redirect(request.META.get('HTTP_REFERER', 'home_path'))
    else:
        return redirect(request.META.get('HTTP_REFERER', 'home_path'))


def checkout(request):
    if request.user.is_authenticated:
        cart_info = get_cart_data(request)

        context = {
            'title': 'Оформления заказа',
            'order': cart_info['order'],
            'items': cart_info['products'],
            'shipping_form': ShippingAddressForm()
        }
        return render(request, 'checkout.html', context)


def payment_view(request):
    stripe.api_key = settings.STRIPE_SECRET_KEY
    if request.method == 'POST':
        user_cart = CartForAuthenticatedUser(request)
        cart_info = user_cart.get_cart_info()

        shipping_form = ShippingAddressForm(data=request.POST)
        if shipping_form.is_valid():
            address = shipping_form.save(commit=False)
            address.user = request.user
            address.order = user_cart.get_cart_info()['order']
            address.save()

        total_price = cart_info['cart_total_price']
        session = stripe.checkout.Session.create(
            line_items=[{
                'price_data': {
                    'currency': 'usd',
                    'product_data': {
                        'name': 'Тестовая оплата на сайте ReadMeCompletely'
                    },
                    'unit_amount': int(total_price * 100)
                },
                'quantity': 1
            }],
            mode='payment',
            success_url=request.build_absolute_uri(reverse('success')),
            cancel_url=request.build_absolute_uri(reverse('checkout'))
        )

        return redirect(session.url, 303)


def success_payment(request):
    user_cart = CartForAuthenticatedUser(request)
    cart_info = user_cart.get_cart_info()
    order = cart_info['order']
    order_products = cart_info['products']
    user = request.user
    for item in order_products:
        HistoryOrder.objects.create(
            user=user,
            order_id=order.id,
            product=item.product,
            quantity=item.quantity,
            total_quantity=order.get_cart_total_quantity,
            total_price=order.get_cart_total_price
        )

    order.is_completed = True
    order.is_shipping = True
    order.save()

    user_cart.clear()
    return render(request, 'success.html', {'title': 'Успешная оплата'})