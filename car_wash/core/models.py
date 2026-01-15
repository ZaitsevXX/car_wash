from django.db import models
from django.contrib.auth.models import User
from decimal import Decimal

class Client(models.Model): 
    name = models.CharField(max_length=200, verbose_name='ФИО')
    phone = models.CharField(max_length=20, verbose_name='Телефон')
    car_number = models.CharField(max_length=20, verbose_name='Номер автомобиля')
    # Изменяем FloatField на DecimalField
    discount = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        default=0.0, 
        verbose_name='Скидка (%)'
    )
    
    class Meta:
        verbose_name = 'Клиент'
        verbose_name_plural = 'Клиенты'
    
    def __str__(self):
        return f'{self.name} ({self.car_number})'

class Washer(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='washer')
    position = models.CharField(max_length=100, verbose_name='Должность')
    is_busy = models.BooleanField(default=False, verbose_name='Занят')  # Новое поле
    hire_date = models.DateField(verbose_name='Дата приема')
    
    class Meta:
        verbose_name = 'Мойщик'
        verbose_name_plural = 'Мойщики'
    
    def __str__(self):
        return f'{self.user.get_full_name()}'

class Box(models.Model):
    box_number = models.PositiveIntegerField(verbose_name='Номер бокса')
    place_number = models.PositiveIntegerField(verbose_name='Номер места в боксе')
    is_active = models.BooleanField(default=True, verbose_name='Активен')
    is_busy = models.BooleanField(default=False, verbose_name='Занят')
    
    class Meta:
        verbose_name = 'Бокс/Рабочее место'
        verbose_name_plural = 'Боксы/Рабочие места'
        unique_together = ('box_number', 'place_number')
    
    def __str__(self):
        return f'Бокс {self.box_number}, место {self.place_number}'

class Service(models.Model):
    name = models.CharField(max_length=200, verbose_name='Название услуги')
    description = models.TextField(blank=True, verbose_name='Описание')
    base_price = models.DecimalField(max_digits=8, decimal_places=2, verbose_name='Базовая цена')
    duration_min = models.PositiveIntegerField(verbose_name='Длительность (мин)')
    is_active = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = 'Услуга'
        verbose_name_plural = 'Услуги'
    
    def __str__(self):
        return self.name

class Order(models.Model):
    STATUS_CHOICES = [
        ('planned', 'Запланирован'),
        ('in_work', 'В работе'),
        ('completed', 'Завершен'),
        ('cancelled', 'Отменен'),
    ]
    client = models.ForeignKey(Client, on_delete=models.CASCADE, verbose_name='Клиент')
    service = models.ForeignKey(Service, on_delete=models.CASCADE, verbose_name='Услуга')
    washer = models.ForeignKey(Washer, on_delete=models.SET_NULL, null=True, verbose_name='Мойщик')
    box = models.ForeignKey(Box, on_delete=models.SET_NULL, null=True, verbose_name='Бокс/Место')
    appointment_time = models.DateTimeField(verbose_name='Время записи')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='planned', verbose_name='Статус')
    final_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Итоговая цена')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания заказа')
    
    class Meta:
        verbose_name = 'Заказ'
        verbose_name_plural = 'Заказы'
        ordering = ['-appointment_time']
    
    def __str__(self):
        return f'Заказ #{self.id} от {self.client.name}'
    
    def save(self, *args, **kwargs):
        base_price = self.service.base_price
        discount_percent = self.client.discount
    
        discount_factor = discount_percent / Decimal('100')
        self.final_price = base_price * (1 - discount_factor)
    
        self.final_price = self.final_price.quantize(Decimal('0.01'))
    
        super().save(*args, **kwargs)