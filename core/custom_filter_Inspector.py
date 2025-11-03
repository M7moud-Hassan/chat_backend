from drf_spectacular.openapi import AutoSchema
class CustomAutoSchema(AutoSchema):
    def _get_parameters(self):
        params = super()._get_parameters()
        for param in params:
            for key, value in param.items():
                if key == "description" and value == "A search term.":
                    search_fields = getattr(self.view, 'search_fields', [])
                    flat_search_fields = []
                    for field in search_fields:
                        if isinstance(field, list):
                            flat_search_fields.extend(field)
                        else:
                            flat_search_fields.append(field)
                    param[key] = f"Search by: {', '.join(map(str, flat_search_fields))}"
                elif key == "description" and value == "Which field to use when ordering the results.":
                    ordering_fields = getattr(self.view, 'ordering_fields', [])
                    flat_ordering_fields = []
                    for field in ordering_fields:
                        if isinstance(field, list):
                            flat_ordering_fields.extend(field)
                        else:
                            flat_ordering_fields.append(field)
                    param[key] = f"Order by Ascending: {', '.join(map(str, flat_ordering_fields))} OR " \
                                 f"Order by Descending: {', '.join([f'-{f}' for f in flat_ordering_fields])}"

        return params
    