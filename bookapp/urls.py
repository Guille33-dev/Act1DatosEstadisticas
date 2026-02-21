from django.urls import path
from django.contrib.auth.views import LoginView, LogoutView
from bookapp import views

urlpatterns = [
    path('form', views.BookCreate.as_view(), name='form'),
    path('list', views.BookList.as_view(), name='book_list'),

    path('detail/<int:pk>/', views.BookDetail.as_view(), name='book_detail'),
    path('edit/<int:pk>/', views.BookUpdate.as_view(), name='book_edit'),
    path('delete/<int:pk>/', views.BookDelete.as_view(), name='book_delete'),

    path('stats', views.BookStats.as_view(), name='book_stats'),

    path('register', views.register, name='register'),
    path('login', LoginView.as_view(template_name='bookapp/form.html', redirect_authenticated_user=True), name='login'),
    path('logout', LogoutView.as_view(), name='logout'),
]