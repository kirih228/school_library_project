from django.db import models
from django.urls import reverse
from django.utils import timezone

class Genre(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name='Название жанра')

    class Meta:
        verbose_name = 'Жанр'
        verbose_name_plural = 'Жанры'

    def __str__(self):
        return self.name

class Book(models.Model):
    title = models.CharField(max_length=200, verbose_name='Название')
    author = models.CharField(max_length=100, verbose_name='Автор')
    year = models.PositiveIntegerField(verbose_name='Год издания', null=True, blank=True)
    is_available = models.BooleanField(default=True, verbose_name='В наличии')
    created_at = models.DateTimeField(auto_now_add=True)
    genres = models.ManyToManyField(Genre, blank=True, related_name='books', verbose_name='Жанры')

    class Meta:
        verbose_name = 'Книга'
        verbose_name_plural = 'Книги'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} — {self.author}"

    def get_absolute_url(self):
        return reverse('library:book_detail', kwargs={'pk': self.pk})

class Reader(models.Model):
    first_name = models.CharField(max_length=50, verbose_name='Имя')
    last_name = models.CharField(max_length=50, verbose_name='Фамилия')
    email = models.EmailField(unique=True, verbose_name='Email')
    registered_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата регистрации')

    class Meta:
        verbose_name = 'Читатель'
        verbose_name_plural = 'Читатели'
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f"{self.last_name} {self.first_name}"

class BorrowRecord(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='borrow_records', verbose_name='Книга')
    reader = models.ForeignKey(Reader, on_delete=models.CASCADE, related_name='borrow_records', verbose_name='Читатель')
    borrowed_date = models.DateField(auto_now_add=True, verbose_name='Дата выдачи')
    due_date = models.DateField(verbose_name='Вернуть до')
    returned_date = models.DateField(null=True, blank=True, verbose_name='Дата возврата')

    class Meta:
        verbose_name = 'Запись о выдаче'
        verbose_name_plural = 'Записи о выдаче'
        ordering = ['-borrowed_date']

    def save(self, *args, **kwargs):
        if not self.pk:
            self.book.is_available = False
            self.book.save()
        elif self.returned_date:
            self.book.is_available = True
            self.book.save()
        super().save(*args, **kwargs)