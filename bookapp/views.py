from django.db.models import Avg, Count, Max, Min
from django.views.generic import CreateView, ListView, UpdateView, DeleteView, DetailView, TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.contrib.auth.forms import UserCreationForm

from bookapp.forms import BookForm
from bookapp.models import Book


class BookCreate(PermissionRequiredMixin, CreateView):
    permission_required = 'bookapp.add_book'
    model = Book
    form_class = BookForm
    template_name = 'bookapp/form.html'
    success_url = reverse_lazy('book_list')


class BookList(ListView):
    model = Book
    context_object_name = 'books'
    template_name = 'bookapp/list.html'
    paginate_by = 5  # ajusta a tu gusto (5/10 suele estar bien)

    # Campos permitidos por la rúbrica
    ORDERABLE_FIELDS = {'title', 'pages', 'rating', 'status', 'published_date'}

    def get_ordering(self):
        """
        order=title | -title | pages | -pages | ...
        """
        order = self.request.GET.get('order', 'title').strip()
        if not order:
            return 'title'

        desc = order.startswith('-')
        field = order[1:] if desc else order

        if field not in self.ORDERABLE_FIELDS:
            field = 'title'

        return f'-{field}' if desc else field

    def get_queryset(self):
        qs = super().get_queryset()

        # Filtro por título (q)
        q = (self.request.GET.get('q') or '').strip()
        if q:
            qs = qs.filter(title__icontains=q)

        # Ordenado
        qs = qs.order_by(self.get_ordering(), 'id')
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['q'] = (self.request.GET.get('q') or '').strip()
        ctx['order'] = self.request.GET.get('order', 'title').strip() or 'title'
        return ctx


class BookUpdate(PermissionRequiredMixin, UpdateView):
    permission_required = 'bookapp.change_book'
    model = Book
    form_class = BookForm
    template_name = 'bookapp/form.html'
    success_url = reverse_lazy('book_list')


class BookDelete(PermissionRequiredMixin, DeleteView):
    permission_required = 'bookapp.delete_book'
    model = Book
    template_name = 'bookapp/confirm_delete.html'
    success_url = reverse_lazy('book_list')


class BookDetail(LoginRequiredMixin, DetailView):
    model = Book
    template_name = 'bookapp/detail.html'
    context_object_name = 'book'


class BookStats(LoginRequiredMixin, TemplateView):
    template_name = 'bookapp/stats.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)

        # Estadísticas numéricas
        ctx['max_pages_book'] = Book.objects.order_by('-pages').first()
        ctx['min_pages_book'] = Book.objects.order_by('pages').first()
        ctx['avg_pages'] = Book.objects.aggregate(v=Avg('pages'))['v'] or 0
        ctx['avg_rating'] = Book.objects.exclude(rating__isnull=True).aggregate(v=Avg('rating'))['v'] or 0

        # Gráfico 1: libros por status (pie)
        status_rows = (
            Book.objects
            .values('status')
            .annotate(total=Count('id'))
            .order_by('status')
        )
        # Para que en el gráfico salgan las etiquetas "Pending/Reading/Finished"
        status_label_map = dict(Book.STATUS_CHOICES)
        ctx['status_labels'] = [status_label_map.get(r['status'], r['status']) for r in status_rows]
        ctx['status_counts'] = [r['total'] for r in status_rows]

        # Gráfico 2: libros por rating (bar) (1..5 + opcional "Sin rating")
        rating_rows = (
            Book.objects
            .values('rating')
            .annotate(total=Count('id'))
            .order_by('rating')
        )
        rating_map = {r['rating']: r['total'] for r in rating_rows}

        labels = ['1', '2', '3', '4', '5', 'Sin rating']
        counts = [rating_map.get(i, 0) for i in range(1, 6)] + [rating_map.get(None, 0)]

        ctx['rating_labels'] = labels
        ctx['rating_counts'] = counts

        return ctx


def register(request):
    form = UserCreationForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('book_list')
    return render(request, 'bookapp/form.html', {'form': form})