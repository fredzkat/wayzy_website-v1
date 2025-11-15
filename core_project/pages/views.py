import stripe
from django.conf import settings

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from .models import Tour, Category, Comment, Favorite, Order, OrderItem
from .forms import RegisterForm, CommentForm
from django.urls import reverse
stripe.api_key = settings.STRIPE_SECRET_KEY



def index(request):
    categories = Category.objects.all()
    tours = Tour.objects.filter(in_stock=True)[:8]
    return render(request, 'pages/index.html', {'tours': tours, 'categories': categories})


def catalog(request, category_slug=None):
    categories = Category.objects.all()
    tours = Tour.objects.filter(in_stock=True)
    current_category = None
    if category_slug:
        current_category = get_object_or_404(Category, slug=category_slug)
        tours = tours.filter(category=current_category)
    return render(request, 'pages/catalog.html', {
        'tours': tours,
        'categories': categories,
        'current_category': current_category
    })


def product_detail(request, slug):
    tour = get_object_or_404(Tour, slug=slug)
    comments = tour.comments.filter(parent__isnull=True, is_deleted=False)
    form = CommentForm()
    return render(request, 'pages/detail.html', {
        'tour': tour,
        'comments': comments,
        'form': form
    })


def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')

        if not username or not password:
            messages.error(request, 'Заполните все обязательные поля')
            return render(request, 'pages/register.html')

        if password != password2:
            messages.error(request, 'Пароли не совпадают')
            return render(request, 'pages/register.html')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Пользователь с таким именем уже существует')
            return render(request, 'pages/register.html')

        try:
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password
            )
            login(request, user)
            messages.success(request, 'Регистрация успешна! Добро пожаловать!')
            return redirect('pages:index')
        except Exception as e:
            messages.error(request, f'Ошибка при создании пользователя: {str(e)}')

    return render(request, 'pages/register.html')


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, 'Вы успешно вошли в систему')
            return redirect('pages:index')
        else:
            messages.error(request, 'Неверное имя пользователя или пароль')

    return render(request, 'pages/login.html')


def logout_view(request):
    logout(request)
    messages.info(request, 'Вы вышли')
    return redirect('pages:index')


@login_required
def add_comment(request, product_id):
    tour = get_object_or_404(Tour, id=product_id)
    if request.method == 'POST':
        form = CommentForm(request.POST)
        parent_id = request.POST.get('parent_id')
        if form.is_valid():
            c = form.save(commit=False)
            c.author = request.user
            c.tour = tour
            if parent_id:
                parent = Comment.objects.filter(id=parent_id).first()
                if parent:
                    c.parent = parent
            c.save()
            messages.success(request, 'Комментарий добавлен')
    return redirect(tour.get_absolute_url())


@login_required
def toggle_favorite(request, tour_id):
    tour = get_object_or_404(Tour, id=tour_id)
    favorite, created = Favorite.objects.get_or_create(user=request.user, tour=tour)

    if not created:
        favorite.delete()
        messages.info(request, 'Тур удален из избранного')
    else:
        messages.success(request, 'Тур добавлен в избранное')

    return redirect(request.META.get('HTTP_REFERER', 'pages:index'))


@login_required
def add_comment(request, product_id):
    tour = get_object_or_404(Tour, id=product_id)
    if request.method == 'POST':
        form = CommentForm(request.POST)
        parent_id = request.POST.get('parent_id')
        if form.is_valid():
            c = form.save(commit=False)
            c.author = request.user
            c.tour = tour
            if parent_id:
                parent = Comment.objects.filter(id=parent_id).first()
                if parent:
                    c.parent = parent
            c.save()
            messages.success(request, 'Комментарий добавлен')
    return redirect(tour.get_absolute_url())


@login_required
def add_to_cart(request, product_id):
    tour = get_object_or_404(Tour, id=product_id)
    order, created = Order.objects.get_or_create(
        user=request.user,
        is_completed=False
    )

    # Проверяем, есть ли уже этот тур в корзине
    item, created = OrderItem.objects.get_or_create(
        order=order,
        tour=tour
    )

    if not created:
        item.quantity += 1
        item.save()
        messages.success(request, f'Количество увеличено до {item.quantity}')
    else:
        messages.success(request, 'Тур добавлен в корзину')

    return redirect(request.META.get('HTTP_REFERER', 'pages:index'))


@login_required
def remove_from_cart(request, item_id):
    try:
        # Пробуем найти элемент корзины
        item = OrderItem.objects.get(
            id=item_id,
            order__user=request.user,
            order__is_completed=False
        )
        item.delete()
        messages.success(request, 'Тур удален из корзины')
    except OrderItem.DoesNotExist:
        # Если элемент не найден, показываем сообщение
        messages.error(request, 'Элемент не найден в корзине')
    except Exception as e:
        # Любая другая ошибка
        messages.error(request, f'Ошибка при удалении: {str(e)}')

    return redirect('pages:cart')


@login_required
def cart_view(request):
    order, created = Order.objects.get_or_create(
        user=request.user,
        is_completed=False
    )
    return render(request, 'pages/cart.html', {'order': order})


@login_required
def create_order(request):
    order = get_object_or_404(Order, user=request.user, is_completed=False)
    order.is_completed = True
    order.save()
    messages.success(request, 'Заказ оформлен')
    return redirect('pages:order_success')


def order_success(request):
    return render(request, 'pages/order_success.html')


@login_required
def profile(request):
    if request.method == 'POST':
        user = request.user
        user.first_name = request.POST.get('first_name', '')
        user.last_name = request.POST.get('last_name', '')
        user.email = request.POST.get('email', '')
        user.save()
        messages.success(request, 'Профиль обновлен')
        return redirect('pages:profile')

    return render(request, 'pages/profile.html')


@login_required
def tickets(request):
    # Показываем только завершенные заказы
    orders = Order.objects.filter(
        user=request.user,
        is_completed=True
    ).order_by('-created_at')
    return render(request, 'pages/tickets.html', {'orders': orders})


@login_required
def favorites(request):
    favorites = Favorite.objects.filter(user=request.user)
    return render(request, 'pages/favorites.html', {'favorites': favorites})


@login_required
def create_checkout_session(request):
    order = get_object_or_404(Order, user=request.user, is_completed=False)

    if not order.items.exists():
        messages.error(request, 'Ваша корзина пуста')
        return redirect('pages:cart')

    line_items = []
    for item in order.items.all():
        line_items.append({
            'price_data': {
                'currency': 'usd',
                'product_data': {
                    'name': item.tour.title,
                },
                'unit_amount': int(item.tour.price * 100),
            },
            'quantity': item.quantity,
        })

    try:
        checkout_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=line_items,
            mode='payment',
            success_url=request.build_absolute_uri(
                reverse('pages:payment_success')) + '?session_id={CHECKOUT_SESSION_ID}',
            cancel_url=request.build_absolute_uri(reverse('pages:payment_cancel')),
            customer_email=request.user.email,
        )

        order.stripe_session_id = checkout_session.id
        order.save()

        return redirect(checkout_session.url)

    except Exception as e:
        messages.error(request, f'Ошибка при создании платежа: {str(e)}')
        return redirect('pages:cart')


def payment_success(request):
    session_id = request.GET.get('session_id')

    if session_id:
        try:
            session = stripe.checkout.Session.retrieve(session_id)

            if session.payment_status == 'paid':
                order = Order.objects.get(stripe_session_id=session_id)
                order.is_completed = True
                order.status = 'confirmed'
                order.save()

                messages.success(request, 'Оплата прошла успешно! Ваш заказ подтвержден.')
            else:
                messages.warning(request, 'Платеж не завершен.')

        except (Order.DoesNotExist, stripe.error.StripeError):
            messages.error(request, 'Ошибка при подтверждении платежа.')

    return render(request, 'pages/order_success.html')


def payment_cancel(request):
    messages.info(request, 'Оплата отменена. Вы можете завершить ее позже.')
    return redirect('pages:cart')