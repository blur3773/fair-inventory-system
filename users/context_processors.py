def navigation_context(request):
    return {
        "is_manager": request.user.is_authenticated
        and request.user.has_perm("sales_web.change_sale"),
    }
