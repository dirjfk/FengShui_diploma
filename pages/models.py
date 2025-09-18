from django.db import models
from django.contrib.auth.models import User

# Create your models here.


class Categories(models.Model):
    name = models.CharField(max_length=255, verbose_name='Имя категории')
    slug = models.SlugField(max_length=255)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'


class Products(models.Model):
    name = models.CharField(max_length=255, verbose_name='Название продукта')
    limit_age = models.IntegerField(default=0, blank=True, null=True, verbose_name='Возрастное ограничение')
    size = models.CharField(max_length=255, blank=True, null=True, verbose_name='Размер')
    color = models.CharField(max_length=255, blank=True, null=True, verbose_name='Цвет')
    material = models.CharField(max_length=255, blank=True, null=True, verbose_name='Материал')
    weight = models.FloatField(blank=True, null=True, verbose_name='Вес(кг)')
    discount = models.IntegerField(default=0, blank=True, null=True, verbose_name='Скидка(%)')
    in_stock = models.BooleanField(default=True, verbose_name='В наличии')
    description = models.TextField(verbose_name='Описание')
    price = models.IntegerField(verbose_name='Стоимость')
    slug = models.SlugField(max_length=255)
    category = models.ForeignKey(Categories, on_delete=models.CASCADE, verbose_name='Категория')

    def get_first_photo(self):
        photo = self.gallery_product.all().first()
        if photo is not None:
            return photo.image.url
        else:
            return 'https://www.linkormet.ru/sites/default/files/no_photo_1.jpg'

    def get_all_photo(self):
        try:
            photo = self.gallery_product.all()
            return photo
        except:
            return 404

    def get_final_price(self):
        if self.discount:
            return self.price - (self.price * self.discount / 100)
        return self.price

    class Meta:
        verbose_name = 'Керамическое изделие'
        verbose_name_plural = 'Керамические изделия'


class GalleryProducts(models.Model):
    product = models.ForeignKey(Products, on_delete=models.CASCADE, related_name='gallery_product')
    image = models.ImageField(upload_to='product/image/', verbose_name='Фото')


class Comments(models.Model):
    product = models.ForeignKey(Products, on_delete=models.CASCADE)
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField(verbose_name='Контент комментария')
    created_comment = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return str(self.pk)

    class Meta:
        verbose_name = 'Комментарий'
        verbose_name_plural = 'Комментарии'


class Advertisement(models.Model):
    photo = models.ImageField(upload_to='advertisement/image/', verbose_name='Картинка рекламы')

    class Meta:
        verbose_name = 'Реклама'
        verbose_name_plural = 'Рекламы'


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    fio = models.CharField(max_length=255, blank=True, null=True, verbose_name='ФИО пользователя')
    age = models.IntegerField(blank=True, null=True, verbose_name='Возраст пользователя')
    photo_profile = models.ImageField(upload_to='profile/image', blank=True, null=True, verbose_name='Фото пользователя')

    class Meta:
        verbose_name = 'Профиль'
        verbose_name_plural = 'Профили'


class Favorite(models.Model):
    auth = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(Products, on_delete=models.CASCADE)


class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Покупатель')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата заказа')
    is_completed = models.BooleanField(default=False, verbose_name='Заказ выполнен')
    is_shipping = models.BooleanField(default=True, verbose_name='Заказ в доставке')

    @property
    def get_cart_total_price(self):
        order_products = self.orderproduct_set.all()  # получаем заказанные продукты самого заказа
        total_price = sum([product.get_total_price for product in order_products])
        return total_price

    @property
    def get_cart_total_quantity(self):
        order_products = self.orderproduct_set.all()
        total_quantity = sum([product.quantity for product in order_products])
        return total_quantity

    class Meta:
        verbose_name = 'Заказ'
        verbose_name_plural = 'Заказы'


class OrderProduct(models.Model):
    product = models.ForeignKey(Products, on_delete=models.CASCADE, verbose_name='Продукт')
    order = models.ForeignKey(Order, on_delete=models.CASCADE, verbose_name='Заказ')
    quantity = models.IntegerField(default=0, verbose_name='Кол-во в корзине')

    # Метод который вернет сумму товара в его кол-ве
    @property  # декоратор нужен что-бы было вызывать метод в другой модели
    def get_total_price(self):
        total_price = self.product.price * self.quantity
        return total_price

    class Meta:
        verbose_name = 'Продукт в заказе'
        verbose_name_plural = 'Продукты в заказе'


class ShippingAddress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Покупатель')
    order = models.ForeignKey(Order, on_delete=models.CASCADE, verbose_name='Заказ')
    address = models.CharField(max_length=300, verbose_name='Адрес (ул, дом, кв)')
    phone_number = models.CharField(max_length=100, verbose_name='Номер телефона')
    sub_phone_number = models.CharField(max_length=100, blank=True, null=True, verbose_name='Доп. номер телефона')
    sub_info = models.TextField(blank=True, null=True, verbose_name='Доп. информация')

    class Meta:
        verbose_name = 'Адрес доставки'
        verbose_name_plural = 'Адреса доставки'


class HistoryOrder(models.Model):
    order_id = models.IntegerField(verbose_name='Номер заказа')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(Products, on_delete=models.CASCADE)
    quantity = models.IntegerField(verbose_name='Кол-во')
    total_quantity = models.IntegerField(verbose_name='Общее кол-во товаров')
    total_price = models.IntegerField(verbose_name='Общая стоимость товаров')


class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.email}"