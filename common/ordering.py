from rest_framework.filters import OrderingFilter


class AliasOrderingFilter(OrderingFilter):
    """?ordering=-name style sorting, where a view maps public names to model fields."""

    def get_ordering(self, request, queryset, view):
        raw = request.query_params.get(self.ordering_param)
        aliases = getattr(view, 'ordering_aliases', {})
        if raw:
            fields = []
            for term in raw.split(','):
                term = term.strip()
                key = term.lstrip('-')
                if key in aliases:
                    fields.append(('-' if term.startswith('-') else '') + aliases[key])
            if fields:
                return fields
        return self.get_default_ordering(view)
