from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.urls import reverse_lazy
from django.db.models import Q
from django.utils import timezone
from datetime import timedelta
from .models import Book, Genre, BorrowRecord, Reader
from .forms import BookForm, RegisterForm


class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        user = self.request.user
        check = user.groups.filter(name='Librarian').exists()
        return user.is_superuser or check


class BookListView(ListView):
    model = Book
    template_name = 'library/book_list.html'
    context_object_name = 'books'
    paginate_by = 10

    def get_queryset(self):
        queryset = Book.objects.all().prefetch_related('genres').order_by('-created_at')
        query = self.request.GET.get('q')
        genre_id = self.request.GET.get('genre')
        if query:
            queryset = queryset.filter(Q(title__icontains=query) | Q(author__icontains=query))
        if genre_id:
            queryset = queryset.filter(genres__id=genre_id)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['genres'] = Genre.objects.all()
        return context


class BookDetailView(DetailView):
    model = Book
    template_name = 'library/book_detail.html'


class BookCreateView(StaffRequiredMixin, CreateView):
    model = Book
    form_class = BookForm
    template_name = 'library/book_form.html'
    success_url = reverse_lazy('library:book_list')


class BookUpdateView(StaffRequiredMixin, UpdateView):
    model = Book
    form_class = BookForm
    template_name = 'library/book_form.html'
    success_url = reverse_lazy('library:book_list')


class BookDeleteView(StaffRequiredMixin, DeleteView):
    model = Book
    template_name = 'library/book_confirm_delete.html'
    success_url = reverse_lazy('library:book_list')


@login_required
def book_reserve(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if book.is_available:
        reader, _ = Reader.objects.get_or_create(
            email=request.user.email or f"{request.user.username}@library.local",
            defaults={'first_name': request.user.username, 'last_name': 'Посетитель'}
        )
        BorrowRecord.objects.create(
            book=book,
            reader=reader,
            due_date=timezone.now().date() + timedelta(days=14)
        )
    return redirect('library:book_detail', pk=pk)


@login_required
def toggle_status(request, pk):
    if not (request.user.is_superuser or request.user.groups.filter(name='Librarian').exists()):
        return redirect('library:book_list')

    book = get_object_or_404(Book, pk=pk)
    if not book.is_available:
        last_record = BorrowRecord.objects.filter(book=book, returned_date__isnull=True).first()
        if last_record:
            last_record.returned_date = timezone.now().date()
            last_record.save() 
        else:
            book.is_available = True
            book.save()
    else:
        book.is_available = False
        book.save()
    return redirect(request.META.get('HTTP_REFERER', 'library:book_list'))


@login_required
def profile_view(request):
    reader_email = request.user.email or f"{request.user.username}@library.local"
    reader = Reader.objects.filter(email=reader_email).first()
    
    active_borrows = []
    history_borrows = []
    
    if reader:
        active_borrows = BorrowRecord.objects.filter(reader=reader, returned_date__isnull=True)
        history_borrows = BorrowRecord.objects.filter(reader=reader, returned_date__isnull=False)

    return render(request, 'library/profile.html', {
        'active_borrows': active_borrows,
        'history_borrows': history_borrows
    })


def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('library:book_list')
    else:
        form = RegisterForm()
    return render(request, 'library/register.html', {'form': form})