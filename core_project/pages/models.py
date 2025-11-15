from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse
from django.core.validators import MinValueValidator


class Category(models.Model):
    name = models.CharField(max_length=255, verbose_name='Название категории')
    slug = models.SlugField(max_length=255, unique=True)

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('pages:category_detail', args=[self.slug])

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'


class Tour(models.Model):
    DIFFICULTY_CHOICES = [
        ('easy', 'Лёгкий'),
        ('medium', 'Средний'),
        ('hard', 'Сложный'),
    ]

    title = models.CharField(max_length=255, verbose_name='Название тура')
    description = models.TextField(verbose_name='Описание', blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Цена', validators=[MinValueValidator(0)])
    slug = models.SlugField(max_length=255, unique=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='tours')
    image = models.ImageField(upload_to='tours/', blank=True, null=True, verbose_name='Главное фото')
    country = models.CharField(max_length=100, verbose_name='Страна', default='Узбекистан')
    departure_city = models.CharField(max_length=100, verbose_name='Город вылета', default='Ташкент')
    departure_date = models.DateField(verbose_name='Дата вылета', null=True, blank=True)
    duration_days = models.PositiveIntegerField(verbose_name='Длительность (дней)', default=7)
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES, default='easy', verbose_name='Сложность')
    places_available = models.PositiveIntegerField(verbose_name='Доступно мест', default=20)
    program = models.TextField(verbose_name='Программа тура', blank=True)
    included = models.TextField(verbose_name='Что включено', blank=True)
    in_stock = models.BooleanField(default=True, verbose_name='Доступен для бронирования')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Тур'
        verbose_name_plural = 'Туры'
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('pages:product_detail', args=[self.slug])

    def get_image_url(self):
        if self.image:
            return self.image.url
        return '/static/pages/images/no_photo.jpg'


class Comment(models.Model):
    tour = models.ForeignKey(Tour, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    parent = models.ForeignKey('self', null=True, blank=True, on_delete=models.CASCADE, related_name='replies')
    content = models.TextField(verbose_name='Содержание')
    created_at = models.DateTimeField(auto_now_add=True)
    is_deleted = models.BooleanField(default=False)

    def __str__(self):
        return f'Комментарий {self.pk} от {self.author}'

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Комментарий'
        verbose_name_plural = 'Комментарии'


class Favorite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites')
    tour = models.ForeignKey(Tour, on_delete=models.CASCADE, related_name='favorited_by')

    class Meta:
        unique_together = ('user', 'tour')
        verbose_name = 'Избранное'
        verbose_name_plural = 'Избранные'


class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    created_at = models.DateTimeField(auto_now_add=True)
    is_completed = models.BooleanField(default=False, verbose_name='Оформлен')
    customer_name = models.CharField(max_length=255, blank=True, verbose_name='Имя клиента')
    customer_email = models.EmailField(blank=True, verbose_name='Email клиента')
    customer_phone = models.CharField(max_length=20, blank=True, verbose_name='Телефон клиента')
    status = models.CharField(max_length=20, default='pending', choices=[
        ('pending', 'Ожидает подтверждения'),
        ('confirmed', 'Подтвержден'),
        ('cancelled', 'Отменен')
    ], verbose_name='Статус')
    stripe_session_id = models.CharField(max_length=255, blank=True, null=True, verbose_name='ID сессии Stripe')

    def __str__(self):
        return f'Заказ {self.pk} - {self.user.username}'

    @property
    def total_price(self):
        return sum(item.total_price for item in self.items.all())

    class Meta:
        verbose_name = 'Заказ'
        verbose_name_plural = 'Заказы'
        ordering = ['-created_at']


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    tour = models.ForeignKey(Tour, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(default=1, verbose_name='Количество')

    class Meta:
        verbose_name = 'Элемент заказа'
        verbose_name_plural = 'Элементы заказа'

    @property
    def total_price(self):
        return self.tour.price * self.quantity