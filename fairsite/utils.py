"""Общий контекст и настройки постраничного вывода CBV."""


class DataMixin:
    title_page = None
    paginate_by = 10
    extra_context = None

    def get_mixin_context(self, context, **kwargs):
        if self.title_page:
            context["title"] = self.title_page
        context.update(kwargs)
        return context

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        params = self.request.GET.copy()
        params.pop("page", None)
        return self.get_mixin_context(
            context, page_query=params.urlencode(),
        )
