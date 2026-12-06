from django.views.generic import TemplateView

from fairsite.utils import DataMixin


class HomePageView(DataMixin, TemplateView):
    template_name = "homepage/index.html"
    title_page = "Главная"
